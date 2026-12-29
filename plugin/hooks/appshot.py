"""Local previews for native app screens."""
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
from urllib.parse import quote

import look
import render
import store

# Keep the first two at normal text size so each comparison changes one thing.
# Label, logical viewport width and height, text scale, dark appearance.
CASES = [("small", 320, 640, 1, False), ("usual", 390, 844, 1, False),
         ("large", 320, 640, 2, False), ("dark", 390, 844, 1, True)]
EXTENSIONS = {".jsx", ".tsx", ".js", ".ts", ".dart", ".swift", ".kt"}


class Unavailable(Exception):
    """Explain which local preview a person could use instead."""


# Flutter


def _flutter_sdk(root):
    candidates = [root / ".fvm/flutter_sdk/bin/flutter"]
    for path in (root / "android/local.properties", root / "local.properties"):
        if path.is_file() and root in path.resolve().parents:
            sdk = re.search(r"(?m)^\s*flutter\.sdk\s*=\s*(.+)$", path.read_text(errors="replace"))
            if sdk:
                candidates.append(root / sdk[1].strip() / "bin/flutter")
    if os.environ.get("FLUTTER_ROOT"):
        candidates.append(Path(os.environ["FLUTTER_ROOT"]) / "bin/flutter")
    on_path = shutil.which("flutter")
    if on_path:
        candidates.append(Path(on_path))
    for command in candidates:
        if command.is_file() and os.access(command, os.X_OK):
            return command.resolve()
    raise Unavailable("No local Flutter SDK found. Set FLUTTER_ROOT or supply device screenshots.")


_FLUTTER_TEST = r"""
import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import '../@source' as screen;

bool clipped(RenderParagraph p) {
  if (p.didExceedMaxLines) return true;
  if (p.overflow != TextOverflow.visible &&
      (p.textSize.width > p.size.width + 0.5 || p.textSize.height > p.size.height + 0.5)) {
    return true;
  }
  // Compare painted lines, not the unused space in a stretched paragraph.
  // Children beyond a scrolling viewport can still be brought into view.
  RenderObject child = p;
  while (child.parent != null) {
    final parent = child.parent!;
    if (parent is RenderAbstractViewport) break;
    final clip = parent.describeApproximatePaintClip(child);
    if (clip != null) {
      final transform = p.getTransformTo(parent);
      final selection = TextSelection(baseOffset: 0, extentOffset: p.text.toPlainText(
        includeSemanticsLabels: false).length);
      for (final box in p.getBoxesForSelection(selection)) {
        final line = MatrixUtils.transformRect(transform, box.toRect());
        if (!line.isEmpty && clip.inflate(1).intersect(line) != line) return true;
      }
    }
    child = parent;
  }
  return false;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    final manifest = jsonDecode(await rootBundle.loadString('FontManifest.json')) as List;
    // An inner MaterialApp replaces the host theme. Without its default family
    // widget tests paint solid boxes even when the preview caption is readable.
    for (final name in ['Preview', 'Roboto']) {
      if (manifest.any((family) => family['family'] == name)) continue;
      final fallback = FontLoader(name);
      for (final path in jsonDecode(Platform.environment['PRODESIGN_FONTS']!)) {
        fallback.addFont(File(path).readAsBytes().then((data) => ByteData.sublistView(data)));
      }
      await fallback.load();
    }
    for (final family in manifest) {
      final loader = FontLoader(family['family']);
      for (final font in family['fonts']) {
        loader.addFont(rootBundle.load(font['asset']));
      }
      await loader.load();
    }
  });

  void shot(String id, double w, double h, double scale, bool dark) {
    testWidgets(id, (tester) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = Size(w, h);
      final brightness = dark ? Brightness.dark : Brightness.light;
      tester.platformDispatcher.platformBrightnessTestValue = brightness;
      tester.platformDispatcher.textScaleFactorTestValue = scale;
      final key = GlobalKey();
      // Keep Flutter's visible overflow warnings in the picture.
      final report = FlutterError.onError!;
      FlutterError.onError = (details) {
        if (details.exceptionAsString().contains('overflowed by')) {
          print('PREVIEW_OVERFLOW $id');
        } else {
          report(details);
        }
      };
      try {
        final subject = @subject;
        await tester.pumpWidget(RepaintBoundary(key: key, child: MaterialApp(
          debugShowCheckedModeBanner: false,
          theme: ThemeData(brightness: brightness, fontFamily: 'Preview'),
          builder: (context, child) => MediaQuery(
            data: MediaQuery.of(context).copyWith(textScaler: TextScaler.linear(scale)),
            child: child!,
          ),
          home: Material(child: subject),
        )));
        await tester.pump(const Duration(milliseconds: 500));
        // A button style can omit its font entirely. Supply only the missing
        // inherited family. Preserve the actual text and any styled children.
        var inherited = false;
        for (final p in tester.renderObjectList<RenderParagraph>(find.byType(RichText))) {
          if (p.text.style?.fontFamily == null && p.text.style?.fontFamilyFallback == null) {
            p.text = TextSpan(style: const TextStyle(fontFamily: 'Preview'), children: [p.text]);
            inherited = true;
          }
        }
        if (inherited) {
          print('PREVIEW_FONT $id');
          await tester.pump();
        }
      } finally {
        FlutterError.onError = report;
      }
      if (find.byWidgetPredicate((w) => w is ProgressIndicator && w.value == null).evaluate().isNotEmpty) {
        print('PREVIEW_BUSY $id');
      }
      final cut = <String>{};
      for (final p in tester.renderObjectList<RenderParagraph>(find.byType(RichText))) {
        if (p.hasSize && clipped(p)) {
          final text = p.text.toPlainText(includeSemanticsLabels: false).trim();
          if (text.isNotEmpty) cut.add(text);
        }
      }
      File('test/$id.clips.json').writeAsStringSync(jsonEncode(cut.toList()));
      await tester.runAsync(() async {
        final boundary = key.currentContext!.findRenderObject() as RenderRepaintBoundary;
        final view = await boundary.toImage();
        final recorder = ui.PictureRecorder();
        final canvas = Canvas(recorder);
        canvas.drawImage(view, Offset.zero, Paint());
        canvas.drawRect(Rect.fromLTWH(0, h, w, 48), Paint()..color = Colors.black);
        final caption = TextPainter(
          textDirection: TextDirection.ltr,
          text: TextSpan(
            style: const TextStyle(color: Colors.white, fontFamily: 'Preview', fontSize: 13),
            text: 'Computer preview · Flutter · not a phone\n'
                '${w.toInt()} × ${h.toInt()} · text ${scale.toInt()}× · ${brightness.name}',
          ),
        )..layout(maxWidth: w - 20);
        caption.paint(canvas, Offset(10, h + 8));
        final image = await recorder.endRecording().toImage(view.width, view.height + 48);
        final png = await image.toByteData(format: ui.ImageByteFormat.png);
        final output = Platform.environment['PRODESIGN_OUTPUT']!;
        await File('$output/$id.png').writeAsBytes(png!.buffer.asUint8List());
        image.dispose();
        view.dispose();
      });
      await tester.pumpWidget(const SizedBox.shrink());
    });
  }
@cases
}
"""


def _flutter_example(uri, widget, positional=(), named=()):
    # Use the project's real test fixtures, never invent a working service.
    def sample(name):
        return "sample" + name[0].upper() + name[1:]

    args = ", ".join([sample(n) for n in positional] + [f"{n}: {sample(n)}" for n in named])
    hint = "Replace sample values with local test data" if args else "Provide the missing state around the widget"
    return (f"{hint} in test/screen_preview.dart, then run {store.command()} see test/screen_preview.dart --preview.\n"
            "import 'package:flutter/material.dart';\n"
            f"import '{uri}' as app;\n"
            f"Widget prodesignPreview() => app.{widget}({args});")


def _flutter_entry(source, text, uri):
    # Recognize common declarations only. Never invoke main() or guess the
    # first widget in a file with several possible screens.
    # Ignore commented-out roots and string examples of runApp.
    code = re.sub(r"""(?://[^\n]*|/\*.*?\*/|'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*")""",
                  " ", text, flags=re.S)
    if re.search(r"(?m)^\s*(?:Widget|Future<Widget>)\s+prodesignPreview\s*\(\s*\)", code):
        return "prodesignPreview"
    widgets = re.findall(r"\bclass\s+([A-Za-z]\w*)\s+extends\s+(?:\w+\.)?(?:Stateful|Stateless)Widget\b", code)
    if not widgets:
        raise Unavailable("Expose a public widget in this file, e.g. Widget prodesignPreview() => MyScreen();")
    roots = re.findall(r"\brunApp\s*\(\s*(?:const\s+)?([A-Za-z]\w*)\s*\(", code)
    known_root = source.name == "main.dart" and len(roots) == 1 and roots[0] in widgets
    widget = roots[0] if known_root else widgets[0]
    # Give an early recipe for common constructor fields. Let the compiler
    # diagnose other signatures rather than trying to parse all of Dart.
    ctor = re.search(rf"(?:^|[{{;])\s*(?:const\s+)?{widget}\s*\(([^()]*)\)", code, re.M)
    args = ctor[1] if ctor else ""
    field = r"(?:this\.|super\.|[\w<>?]+\s+)(\w+)\s*(?=,|}|$)"
    required = re.split(r"[{\[]", args, 1)[0]
    positional = re.findall(r"(?:^|,)\s*" + field, required)
    named = re.findall(r"\brequired\s+" + field, args)
    if len(widgets) > 1 and not known_root:
        example = _flutter_example(uri, widget, positional, named)
        raise Unavailable(f"Choose a widget from {', '.join(widgets)}. " + example)
    if positional or named:
        needs = ", ".join(positional + named)
        raise Unavailable(f"{widget} needs {needs}. " + _flutter_example(uri, widget, positional, named))
    return widget


def _flutter_failure(log, uri, widget):
    clean = re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", log)
    lines = [" ".join(line.split()) for line in clean.splitlines() if line.strip()]
    problem = next((line for line in lines if re.search(r"\bError:|Operation not permitted|Permission denied", line)), "")
    if not problem:
        for i, line in enumerate(lines):
            if "EXCEPTION CAUGHT" in line or "The following " in line and "was thrown" in line:
                problem = next((x for x in lines[i+1:] if not x.startswith(("The following ", "When the exception", "#"))), "")
                break
    if not problem:
        problem = next((line for line in lines if "Exception" in line or "Error" in line), "")
    why = f"Flutter could not draw {widget}."
    if problem:
        why += " " + problem[:260].rstrip(".") + "."
    if "'_' is already declared" in problem:
        return why + " Give the repeated callback parameters distinct names, e.g. (context, index), and retry."
    if "resolve the package" in problem:
        return why + " Resolve the missing package locally or import a screen without that dependency."
    if "Operation not permitted" in problem or "Permission denied" in problem:
        return why + " Check access to this path before retrying."
    if "Error:" in problem and "prodesign_preview_test.dart" not in problem:
        return why + " Fix the source or dependency above and retry."
    if widget == "prodesignPreview":
        return why + " Check the preview factory and replace phone services with in-memory test data."
    return why + " " + _flutter_example(uri, widget)


def flutter(source, root, output):
    command = _flutter_sdk(root)
    config = root / ".dart_tool/package_config.json"
    if not config.is_file() or root not in config.resolve().parents:
        raise Unavailable("Resolve Flutter dependencies locally first, including flutter_test.")
    if root not in source.resolve().parents:
        raise Unavailable("The Flutter screen must be inside the project.")
    relative = source.relative_to(root)
    uri = "../" + quote(str(relative))
    try:
        packages = json.loads(config.read_text())
        for package in packages["packages"]:
            if package["rootUri"].rstrip("/") == root.as_uri():
                package["rootUri"] = "../"
            # Match fixture imports so Dart sees one type for each model.
            if (package["rootUri"].rstrip("/") == ".." and relative.parts[0] == "lib"
                    and re.fullmatch(r"[a-zA-Z_]\w*", package.get("name", ""))):
                uri = f"package:{package['name']}/{quote(str(relative.relative_to('lib')))}"
    except (ValueError, KeyError, TypeError, AttributeError):
        raise Unavailable("Resolve Flutter dependencies again. The package config is invalid.")
    widget = _flutter_entry(relative, source.read_text(errors="replace"), uri)
    in_test = relative.parts[0] == "test"

    directory = command.parent / "cache/artifacts/material_fonts"
    fonts = sorted(directory.glob("Roboto-*.ttf"))
    if not fonts:
        fonts = [p for p in (Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
                             Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")) if p.is_file()]
    if not fonts:
        raise Unavailable("No local Flutter or system font found for the preview.")

    def ignore(folder, names):
        skip = {".git", ".fvm", ".work", ".prodesign", ".prouxui", "build", "Pods", ".gradle", "node_modules"}
        if Path(folder) == root:
            skip.add(".dart_tool")
            if not in_test:
                skip.add("test")
        if Path(folder) == root / "test":
            skip.add("flutter_test_config.dart")
        return skip | {name for name in names if (Path(folder) / name).is_symlink()
                       or Path(folder) / name == scratch}

    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp).resolve()
        copy = scratch / "app"
        shutil.copytree(root, copy, ignore=ignore)
        (copy / ".dart_tool").mkdir()
        (copy / ".dart_tool/package_config.json").write_text(json.dumps(packages))
        graph = config.with_name("package_graph.json")
        if graph.is_file() and root in graph.resolve().parents:
            shutil.copyfile(graph, copy / ".dart_tool/package_graph.json")
        cases = "\n".join(f"  shot('{name}', {w}, {h}, {scale}, {str(dark).lower()});"
                          for name, w, h, scale, dark in CASES)
        test = Path("test/prodesign_preview_test.dart")
        if relative == test:
            raise Unavailable("Use a different name for the preview file, e.g. test/screen_preview.dart.")
        (copy / test.parent).mkdir(exist_ok=True)
        subject = f"screen.{widget}()"
        if widget == "prodesignPreview":
            subject = ("(await tester.runAsync(() => Future<Widget>.sync(() => screen.prodesignPreview())"
                       ".timeout(const Duration(seconds: 10))))!")
        (copy / test).write_text(_FLUTTER_TEST.replace("@subject", subject).replace("@cases", cases)
                                 .replace("@source", quote(str(relative))))
        env = dict(os.environ, PRODESIGN_OUTPUT=str(output), PRODESIGN_FONTS=json.dumps(list(map(str, fonts))),
                   FLUTTER_STORAGE_BASE_URL="http://127.0.0.1:1", PUB_HOSTED_URL="http://127.0.0.1:1",
                   FLUTTER_SUPPRESS_ANALYTICS="true", CI="true")
        result = subprocess.run([str(command), "--suppress-analytics", "--no-version-check", "test",
                                 "--no-pub", str(test)], cwd=copy, env=env, timeout=120,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        clips = []
        for name, *_ in CASES:
            path = copy / "test" / f"{name}.clips.json"
            if path.is_file() and copy.resolve() in path.resolve().parents:
                labels = json.loads(path.read_text())
                if not isinstance(labels, list) or not all(isinstance(item, str) for item in labels):
                    raise Unavailable("Flutter returned invalid clipping measurements.")
                for text in labels[:5]:
                    label = json.dumps(" ".join(text.split())[:120], ensure_ascii=False)
                    clips.append(f"Flutter clipped text in {name}: {label}")
    if result.returncode:
        raise Unavailable(_flutter_failure(result.stdout, uri, widget))
    notes = [f"{widget} in a Material test host with {fonts[0].stem.split('-')[0]} and bundled fonts."]
    if widget == "prodesignPreview":
        notes.append("Custom preview factory. Verify its sample data and any stand-ins against the real app.")
    for name, *_ in CASES:
        if f"PREVIEW_OVERFLOW {name}" in result.stdout:
            notes.append(f"Flutter reported a layout overflow in {name}.")
    if "PREVIEW_FONT " in result.stdout:
        notes.append("Preview font supplied for text without a font family. Check spacing in the app.")
    busy = [name for name, *_ in CASES if f"PREVIEW_BUSY {name}" in result.stdout]
    if busy:
        notes.append(f"Progress indicator in {', '.join(busy)}. If still loading, the finished screen is "
                     "unchecked. Supply loaded sample data in a prodesignPreview() factory.")
    return notes + clips


# React Native


def _rn_bundle(source, root):
    # Use esbuild's local binary directly. Only the browser runs app code.
    modules = root / "node_modules"
    build = modules / "esbuild/bin/esbuild"
    web = modules / "react-native-web"
    if not build.is_file() or not web.is_dir():
        raise Unavailable("RN Web preview needs local esbuild and react-native-web.")
    with build.open("rb") as binary:
        if binary.read(2) == b"#!":
            raise Unavailable("RN Web preview needs the native esbuild binary.")
    entry = f"""
        import React from 'react';
        import {{createRoot}} from 'react-dom/client';
        import Screen from {json.dumps(str(source))};
        createRoot(document.getElementById('root')).render(React.createElement(Screen));
    """
    with tempfile.TemporaryDirectory() as tmp:
        safe = Path(tmp) / "safe.js"
        safe.write_text(f"""
            export {{View as SafeAreaView, View as SafeAreaProvider}} from {json.dumps(str(web))};
            export const useSafeAreaInsets = () => ({{top:0,right:0,bottom:0,left:0}});
            window.usedSafeAreaStandIn = true;
        """)
        result = subprocess.run([
            build, "--bundle", "--minify", "--jsx=automatic", "--loader:.js=jsx",
            "--alias:react-native=react-native-web", f"--alias:react-native-safe-area-context={safe}",
            "--resolve-extensions=.web.tsx,.web.ts,.web.jsx,.web.js,.tsx,.ts,.jsx,.js,.json",
            "--define:__DEV__=false", "--log-limit=1",
            *[f"--loader:.{ext}=dataurl" for ext in ("png", "jpg", "jpeg", "webp", "svg")],
        ], input=entry, cwd=root, capture_output=True, text=True, timeout=30)
    if result.returncode:
        missing = re.search(r'Could not resolve "([^"\n]+)"', result.stderr)
        if missing:
            raise Unavailable(f"RN Web could not resolve {missing[1][:160]}. Use a web-compatible preview "
                              "with local sample data or capture the screen in the native app.")
        raise Unavailable("RN Web could not bundle this screen. " + result.stderr.strip()[:240])
    return result.stdout


_RN_FRAME = """
(bundle, height) => {
  document.body.style.cssText = 'margin:0;background:#172131;color:white;text-align:center;font:13px/19px system-ui';
  const frame = document.createElement('iframe');
  frame.style.cssText = 'display:block;border:0;background:white;width:100%;height:' + height + 'px';
  document.body.append(frame);
  const win = frame.contentWindow;
  win.document.body.style.margin = '0';
  win.document.body.innerHTML = '<div id="root" style="display:flex;flex-direction:column;height:100vh"></div>';
  win.eval(bundle);
}
"""

# Measure before changing any inherited sizes. Keep layout boxes at their original scale.
_RN_SCALE = """
scale => {
  const win = frames[0], root = win.document.getElementById('root');
  if (!root.childElementCount) throw Error('No screen rendered. Supply a default export that works without props.');
  if (scale !== 1) {
    const sizes = Array.from(root.querySelectorAll('*'), el => {
      const s = win.getComputedStyle(el);
      return [el, parseFloat(s.fontSize), parseFloat(s.lineHeight)];
    });
    for (const [el, font, line] of sizes) {
      el.style.fontSize = font * scale + 'px';
      if (line) el.style.lineHeight = line * scale + 'px';
    }
  }
  return !!win.usedSafeAreaStandIn;
}
"""

# Check each wrapped line against actual clips. A scroll port ends the check
# on its scrolling axis because the user can bring that text into view.
_RN_CLIPPED = r"""
(() => {
  const win = frames[0], doc = win.document, cuts = new Set();
  const walk = doc.createTreeWalker(doc.getElementById('root'), NodeFilter.SHOW_TEXT);
  const range = doc.createRange();
  while (cuts.size < 5 && walk.nextNode()) {
    const node = walk.currentNode, el = node.parentElement;
    const text = node.data.replace(/\s+/g, ' ').trim().slice(0, 100);
    if (!text || !el.checkVisibility({opacityProperty:true, visibilityProperty:true})) continue;
    range.selectNodeContents(node);
    const lines = Array.from(range.getClientRects()).filter(r => r.width && r.height);
    let x = true, y = true;
    for (let p = el; p && (x || y); p = p.parentElement) {
      const s = win.getComputedStyle(p);
      if (s.display === 'inline') continue;
      if (/auto|scroll/.test(s.overflowX)) x = false;
      if (/auto|scroll/.test(s.overflowY)) y = false;
      const clipX = x && /hidden|clip/.test(s.overflowX);
      const clipY = y && /hidden|clip/.test(s.overflowY);
      if (!clipX && !clipY) continue;
      const box = p.getBoundingClientRect(), left = box.left + p.clientLeft, top = box.top + p.clientTop;
      if (lines.some(r =>
          (clipX && (r.left < left - 2 || r.right > left + p.clientWidth + 2)) ||
          (clipY && (r.top < top - 2 || r.bottom > top + p.clientHeight + 2)))) {
        cuts.add(text);
        break;
      }
    }
  }
  return [...cuts];
})()
"""


def react_native(source, root, output):
    notes = ["RN Web approximates native layout. Large text scales CSS fonts and line heights."]
    safe = "Stand-in · safe area with zero insets"
    try:
        bundle = _rn_bundle(source, root)
        with render.shared(), render.Page() as page:
            for name, width, height, scale, dark in CASES:
                page.open("about:blank", width, dark=dark, height=height + 64)
                page.run(f"({_RN_FRAME})({json.dumps(bundle)}, {height})")
                page.run("frames[0].eval(" + json.dumps(render.SETTLED) + ")")
                stand_in = page.run(f"({_RN_SCALE})({scale})")
                for text in page.run(_RN_CLIPPED):
                    notes.append(f"{name} · text {scale}× · clipped text {json.dumps(text, ensure_ascii=False)}")
                label = ("Computer preview · RN Web · not a phone\n"
                         f"{width} × {height} · text {scale}× · {'dark' if dark else 'light'}")
                if stand_in:
                    label += "\n" + safe
                    if safe not in notes:
                        notes.append(safe)
                page.run(f"document.body.append(Object.assign(document.createElement('div'), "
                         f"{{innerText:{json.dumps(label)},style:'padding-top:4px'}}))")
                page.picture(output / f"{name}.png")
    except (OSError, subprocess.TimeoutExpired, render.CannotOpen) as error:
        raise Unavailable(f"RN Web preview failed. {error}") from error
    return notes


def inventory(*args):
    """Only list available targets. The agent checks the project and runs the proposed steps."""
    result = look.quietly(*args, wait=5)
    if result and result.returncode == 0:
        return result.stdout.decode(errors="replace")
    return ""


def device_settings():
    """Use the usual precedence without renaming an older project's settings folder."""
    def folder(place):
        current = place / store.FOLDER
        return current if current.exists() else place / store.OLD_FOLDER

    here = Path.cwd()
    personal = os.environ.get("PRODESIGN_HOME") or folder(Path.home())
    wanted = {key: store.SETTINGS[key][1] for key in ("iphone", "android")}
    for parent in (here, *here.parents):
        if parent == Path.home():
            break
        if folder(parent).is_dir():
            wanted.update(store.read_settings(folder(parent)))
            break
    wanted.update(store.read_settings(personal))
    return wanted


# iOS route


def _xcode_launch(root, device):
    projects = sorted(root.glob("*.xcodeproj"))
    targets = sorted(root.glob("*.xcworkspace")) or projects
    if len(targets) != 1:
        return []
    target = targets[0]
    option = "-workspace" if target.suffix == ".xcworkspace" else "-project"
    schemes = {p.stem for folder in {target, *projects}
               for p in folder.glob("xcshareddata/xcschemes/*.xcscheme")}
    # Xcode can also create the scheme implicitly for a single app target.
    if len(schemes) > 1 and target.stem not in schemes:
        return []
    scheme = next(iter(schemes)) if len(schemes) == 1 else target.stem
    project = f"{option} {shlex.quote(str(target))}"
    return [
        "Check the app scheme first. If Xcode chose a different name, use it below.",
        f"xcodebuild {project} -list -skipPackageUpdates -disableAutomaticPackageResolution",
        f'xcodebuild {project} -scheme {shlex.quote(scheme)} -configuration Debug '
        f'-destination "platform=iOS Simulator,id={device}" -derivedDataPath "$shots/build" '
        '-skipPackageUpdates -disableAutomaticPackageResolution build',
        'app=$(find "$shots/build/Build/Products/Debug-iphonesimulator" -maxdepth 1 -name "*.app" -type d)',
        'test -d "$app" && bundle=$(/usr/libexec/PlistBuddy -c "Print :CFBundleIdentifier" "$app/Info.plist") '
        f'&& xcrun simctl install {device} "$app" && xcrun simctl launch {device} "$bundle"',
    ]


def _ios_launch(root, kind, device):
    if kind == "ios":
        return _xcode_launch(root, device)
    if kind == "flutter":
        try:
            sdk = shlex.quote(str(_flutter_sdk(root)))
        except Unavailable:
            return []
        if (root / "ios").is_dir():
            return ["FLUTTER_STORAGE_BASE_URL=http://127.0.0.1:1 PUB_HOSTED_URL=http://127.0.0.1:1 "
                    f"{sdk} --suppress-analytics --no-version-check run --no-pub --no-resident -d {device}"]
    if kind == "expo" and (root / "node_modules/.bin/expo").is_file():
        if (root / "ios").is_dir():
            return [f"EXPO_OFFLINE=1 ./node_modules/.bin/expo run:ios --device {device} --no-install"]
        return [
            "Use an existing Expo Go only if this app supports it. Check it is installed first.",
            f"xcrun simctl get_app_container {device} host.exp.Exponent app",
            "If needed, start this bundle in another terminal in the project.",
            "EXPO_OFFLINE=1 ./node_modules/.bin/expo start --go --localhost --port 8081",
            f"xcrun simctl openurl {device} exp://127.0.0.1:8081",
        ]
    if kind == "rn" and (root / "ios").is_dir() and (root / "node_modules/.bin/react-native").is_file():
        return [f"./node_modules/.bin/react-native run-ios --udid {device}"]
    return []


def ios_route(root, kind):
    """A booted simulator can show an existing session even without a local build tool."""
    try:
        groups = json.loads(inventory("xcrun", "simctl", "list", "devices", "available", "-j"))["devices"]
        devices = [d for runtime, group in groups.items() if "iOS" in runtime
                   for d in group if d.get("isAvailable", True) and d.get("state") in ("Booted", "Shutdown")
                   and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", d.get("udid", ""))]
    except (ValueError, TypeError, KeyError, AttributeError):
        return None
    if not devices:
        return None
    chosen = max(devices, key=lambda d: (d["state"] == "Booted", str(d.get("name")).startswith("iPhone")))
    running, device = chosen["state"] == "Booted", chosen["udid"]
    launch = _ios_launch(root, kind, device)
    if not running and not launch:
        return None
    capture = f'xcrun simctl io {device} screenshot "$shots/usual.png" && open "$shots/usual.png"'
    lines = [f"iOS Simulator {device} ({chosen['state']}). Use one shell. Stop on any failure.",
             'shots=$(mktemp -d)']
    if not running:
        lines += [f"time (xcrun simctl boot {device} && xcrun simctl bootstatus {device} -b)"]
    lines.append(f"open -a Simulator --args -CurrentDeviceUDID {device}")
    if running:
        lines += ["Check the active window first. If this app is open, capture it and skip the build.",
                  capture.replace("usual.png", "active.png")]
    if launch:
        lines += ["Build and launch only if needed.", f"cd {shlex.quote(str(root))}", *launch]
    else:
        lines.append("If this app is unavailable, try the next route.")
    lines += ["Navigate to the requested screen. Verify it in the picture. Change the filename for each state.",
              capture]
    if kind in ("expo", "rn"):
        lines.append("Stop only a bundler you started.")
    if not running:
        lines += ["Even on failure, shut down only if your boot succeeded.", f"xcrun simctl shutdown {device}"]
    return running, lines


# Android route


def _android_launch(root, kind, serial, adb):
    if kind == "flutter":
        try:
            sdk = shlex.quote(str(_flutter_sdk(root)))
        except Unavailable:
            return []
        if not (root / "android").is_dir():
            return []
        return ["FLUTTER_STORAGE_BASE_URL=http://127.0.0.1:1 PUB_HOSTED_URL=http://127.0.0.1:1 "
                f"{sdk} --suppress-analytics --no-version-check run --no-pub --no-resident -d {serial}"]

    lines = []
    if kind in ("expo", "rn"):
        cli = "./node_modules/.bin/" + ("expo" if kind == "expo" else "react-native")
        if not (root / cli).is_file():
            return []
        metro = "Start Metro in another terminal here only if this project is not already serving on 8081."
        if kind == "expo" and not (root / "android/gradlew").is_file():
            return [
                "Continue only if this app supports Expo Go and it is already installed.",
                f"{adb} shell pm path host.exp.exponent",
                metro, f"{cli} start --offline --go --localhost --port 8081",
                f"{adb} shell am start -a android.intent.action.VIEW -d exp://10.0.2.2:8081 -p host.exp.exponent",
            ]
        args = "--offline --localhost" if kind == "expo" else "--host 127.0.0.1"
        lines = [metro, f"{cli} start {args} --port 8081",
                 f"{adb} reverse --list",
                 "Only if Metro needs forwarding and tcp:8081 is unused on this emulator, run",
                 f"{adb} reverse --no-rebind tcp:8081 tcp:8081", "cd android"]
        root = root / "android"
    if not (root / "gradlew").is_file():
        return []
    # Gradle installDebug can reach a connected phone. Install the built APK by serial instead.
    return lines + [
        "./gradlew --offline assembleDebug",
        "Continue only with one fresh debug APK for this app. Check the variant if there are several.",
        "apk=$(find . -type f -path '*/build/outputs/apk/debug/*.apk')",
        """test -f "$apk" && pkg=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["applicationId"])' """
        '"$(dirname "$apk")/output-metadata.json")',
        f'{adb} install -r "$apk" && {adb} shell am start -W -a android.intent.action.MAIN '
        '-c android.intent.category.LAUNCHER -p "$pkg"',
    ]


def _android_avd(tool):
    roots = [Path(tool).parent.parent, Path.home() / "Library/Android/sdk", Path.home() / "Android/Sdk"]
    roots.extend(Path(os.environ[v]) for v in ("ANDROID_HOME", "ANDROID_SDK_ROOT") if os.environ.get(v))
    candidates = [shutil.which("emulator"), *(str(p / "emulator/emulator") for p in roots)]
    for command in candidates:
        if command and os.path.isabs(command) and os.path.isfile(command) and os.access(command, os.X_OK):
            for name in inventory(command, "-list-avds").splitlines():
                if re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", name):
                    return shlex.quote(command), name
            break
    return None


def android_route(root, kind):
    tool = look.adb()
    if not tool or not os.path.isabs(tool) or not os.path.isfile(tool) or not os.access(tool, os.X_OK):
        return None
    devices = inventory(tool, "devices")
    active = re.search(r"^(emulator-[0-9]+)[ \t]+device[ \t]*$", devices, re.M)
    if active:
        serial = active[1]
    else:
        avd = _android_avd(tool)
        port = next((p for p in range(5554, 5683, 2) if f"emulator-{p}" not in devices), None)
        if not avd or not port:
            return None
        emulator, name = avd
        serial = f"emulator-{port}"
    adb = f"{shlex.quote(tool)} -s {serial}"
    launch = _android_launch(root, kind, serial, adb)
    if not active and not launch:
        return None
    capture = f'{adb} exec-out screencap -p > "$shots/usual.png" && open "$shots/usual.png"'
    lines = [f"Android emulator {serial}. Use one shell. Stop on any failure.", "shots=$(mktemp -d)"]
    if active:
        lines += ["Check the running emulator. Capture only if this app is open, then skip the build.",
                  capture.replace("usual.png", "active.png")]
    else:
        lines += [
            f"{emulator} -avd {name} -port {port} -read-only -no-snapshot-save & emu=$!",
            f'time (limit=$((SECONDS+180)); until [ "$({adb} shell getprop sys.boot_completed 2>/dev/null)" = 1 ]; '
            'do [ "$SECONDS" -lt "$limit" ] && kill -0 "$emu" || exit 1; sleep 1; done) && kill -0 "$emu"',
        ]
    if launch:
        lines += ["Build only if needed. Check that the SDK, Gradle distribution and dependencies are cached. "
                  "Ask before any downloads.", f"cd {shlex.quote(str(root))}", *launch]
    else:
        lines.append("If this app is unavailable, try the next route.")
    lines += ["Navigate to the requested screen. Verify it in the picture. Change the filename for each state.",
              capture]
    if kind in ("expo", "rn"):
        lines.append("Stop only a bundler you started.")
        if launch and (root / "android/gradlew").is_file():
            lines += ["Only if you added the forwarding rule, remove it.", f"{adb} reverse --remove tcp:8081"]
    if not active:
        lines += ["Even on failure, stop only the emulator process you started.", 'kill "$emu"']
    return bool(active), lines


# Command


def is_screen(what):
    """Do not intercept page addresses whose routes happen to end in .js."""
    return (not re.match(r"(?:[a-z][a-z0-9+.-]*:|//|localhost[:/]|127\.)", what, re.I)
            and Path(what).suffix.lower() in EXTENSIONS)


def project_for(source):
    project = Path(store.project_root(os.getcwd())).resolve()
    if project not in source.parents:
        raise Unavailable("Run this from the project containing the screen.")
    if not source.is_file():
        raise Unavailable("There is no screen file at that path. Check the filename.")
    ext = source.suffix.lower()
    if ext not in EXTENSIONS:
        raise Unavailable("Choose a screen source file in this project.")
    native = {".swift": "ios", ".kt": "android"}.get(ext)
    manifest = "pubspec.yaml" if ext == ".dart" else "package.json"
    for root in source.parents:
        if native == "ios" and (any(root.glob("*.xcodeproj")) or any(root.glob("*.xcworkspace"))):
            return native, root
        if native == "android" and (root / "gradlew").is_file():
            return native, root
        if not native and (root / manifest).is_file():
            if ext == ".dart":
                return "flutter", root
            try:
                package = json.loads((root / manifest).read_text())
                if any("expo" in package.get(key, {}) for key in ("dependencies", "devDependencies")):
                    return "expo", root
            except (ValueError, AttributeError, TypeError):
                pass
            return "rn", root
        if root == project:
            break
    if native:
        return native, project
    raise Unavailable(f"No {manifest} above this file in the project. Try a screen in a prepared app.")


def device_plan(root, kind, wanted, source):
    routes = []
    if kind != "android" and wanted["iphone"] in ("simulator", "either"):
        routes.append(ios_route(root, kind))
    if kind != "ios" and wanted["android"] in ("emulator", "either"):
        routes.append(android_route(root, kind))
    choices = [route for route in routes if route]
    if not choices:
        return ""
    running, commands = max(choices, key=lambda route: route[0])
    lines = ["NOT SEEN. Take and open the screenshots now.",
             "If this app is already visible in a desktop window, capture just that window. For a running web "
             f"build use {store.command()} see <local URL>. Otherwise use the target below.",
             "Check that it is the right app and screen before capturing. Use trusted local tools and cached "
             "dependencies only. Ask before downloading anything.",
             "Before cleanup, open each picture. Repeat with fresh filenames for a small screen, large text, dark mode, "
             "the keyboard open and after a harmless press where possible. Restore changed settings. "
             "Leave previously running devices alone.", *commands]
    if not running:
        lines.append("Time the boot. If slow, report the elapsed time and offer framework previews next time.")
    lines.append(f"If unavailable, try the framework preview: {store.command()} see --preview " + shlex.quote(str(source)))
    return "\n".join(lines)


def complete(path, width, height):
    """Reject missing, truncated and wrong-sized captures before offering any pictures."""
    if path.is_symlink() or not path.is_file() or path.stat().st_size < 45:
        return False
    with path.open("rb") as image:
        header = image.read(24)
        image.seek(-12, os.SEEK_END)
        return (header[:16] == b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"
                and int.from_bytes(header[16:20], "big") == width
                and int.from_bytes(header[20:24], "big") >= height
                and image.read() == b"\0\0\0\0IEND\xaeB\x60\x82")


def see(what, name="", preview=False):
    """Only an explicit local screen command runs app code. No device or project output."""
    output, phone = None, []
    try:
        source = Path(what).resolve()
        kind, root = project_for(source)
        wanted = device_settings()
        if not preview:
            plan = device_plan(root, kind, wanted, source)
            if plan:
                return plan, False
        for platform in ("iphone", "android"):
            if (kind, platform) not in (("ios", "android"), ("android", "iphone")) and wanted[platform] in ("phone", "either"):
                phone.append(platform)
        if kind == "ios":
            raise Unavailable("Mac exports can omit SwiftUI controls. Open an Xcode preview of this view.")
        if kind == "android":
            raise Unavailable("Open this composable in Android Studio Preview, or use the project's existing "
                              "Paparazzi or Roborazzi screenshot test if it has one.")
        draw = flutter if kind == "flutter" else react_native
        output = Path(tempfile.mkdtemp(prefix="prodesign-app-"))
        notes = draw(source, root, output)
        lines = [f"PREVIEW of {name or source.name} on this computer. No phone was used.", *notes]
        for key, width, height, _, _ in CASES:
            picture = output / f"{key}.png"
            if not complete(picture, width, height):
                raise Unavailable(f"The {key} picture is incomplete. Try the app's own preview.")
            lines.append(f"Open: {picture}")
        lines.append("Open all four temporary pictures now. Compare the small and usual layouts, twice-sized "
                     "text and dark mode. Look for lost words and controls. Say what you saw and what still "
                     "needs a device. Rendering alone does not check taps, keyboards or screen readers.")
        return "\n".join(lines), True
    except (Unavailable, OSError, ValueError, RuntimeError, subprocess.SubprocessError, render.CannotOpen) as error:
        if output:
            shutil.rmtree(output, ignore_errors=True)
        why = str(error) if isinstance(error, Unavailable) else f"Local preview failed ({type(error).__name__})."
        lines = [f"NOT SEEN. {why}", f"Use {store.command()} see <local URL> for a running web build, or "
                 f"{store.command()} look <picture.png> for an existing screenshot."]
        if phone:
            options = " or ".join(f"{store.command()} look {device}" for device in phone)
            lines.append("Only with the owner's permission for this picture, open the screen and use "
                         f'{options} with --said "<their exact words>".')
        return "\n".join(lines), False
