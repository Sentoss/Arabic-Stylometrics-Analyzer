# PyInstaller: one folder, two programs. ArabicStylometrics opens the screens (no console window);
# arabic-stylometrics is the command line. Run from the repository's root:
#   pyinstaller packaging/program.spec
# models/ must hold morph_model/, irab_model/ and dictionary.db (packaging/get_models.py).
import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = os.path.dirname(SPECPATH)
at = lambda *p: os.path.join(ROOT, *p)
datas = [(at("app", "web"), "app/web"), (at("resources", "form_freq_tashkeela.tsv"), "resources"),
         (at("resources", "camel"), "resources/camel"),
         (at("models"), "models"), (at("LICENSE"), ".")]
import glob
datas += [(f, "layer2/resources") for f in glob.glob(at("layer2", "resources", "*.tsv"))]
datas += collect_data_files("camel_tools", includes=["VERSION", "**/*.json", "**/*.txt"])
# the layers import some of their files by bare name (small_model, morph_rules, …)
paths = [ROOT, at("layer2"), at("layer2b")]
hidden = ["app.engine", "app.readers", "corpus.build", "corpus.benchmark", "layer2.disambiguator", "layer2.full_roots",
          "layer2.lane.lexicon_db", "layer2.supplement", "layer2.wazn", "layer2b.irab", "layer2b.prep_labels",
          "small_model", "morph_rules", "probe_labels", "stem_pattern", "diac_freq", "stylometry.compare",
          "stylometry.genre_norm", "stylometry.irab_features", "stylometry.stem_wazn", "stylometry.wazn_types"]
sys.path.insert(0, ROOT)
a = Analysis([at("packaging", "launch.py")], pathex=paths, datas=datas, hiddenimports=hidden,
             excludes=["torch", "transformers", "pandas", "matplotlib", "tkinter", "IPython", "PIL", "pytest", "sympy", "onnx"])
pyz = PYZ(a.pure)
icon = at("packaging", "icon.ico") if sys.platform == "win32" else None
gui = EXE(pyz, a.scripts, exclude_binaries=True, name="ArabicStylometrics", console=False, icon=icon)
cli = EXE(pyz, a.scripts, exclude_binaries=True, name="arabic-stylometrics-cli", console=True, icon=icon)
COLLECT(gui, cli, a.binaries, a.datas, name="ArabicStylometrics")
