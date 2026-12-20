from pathlib import Path
import subprocess
import sys

SRC_DIR = Path(__file__).resolve().parent
VENV_PYUIC = SRC_DIR.parent / ".venv" / "Scripts" / "pyuic6.exe"
UI_FILE = SRC_DIR / "tableau4.ui"
OUT_FILE = SRC_DIR / "ui_tableau4.py"

EXTRA_LISTS = """
        # Listes latérales injectées automatiquement (préservées après pyuic6)
        if not hasattr(self, "Liste_Actions_Visiteur"):
            self.Liste_Actions_Visiteur = QtWidgets.QListWidget(parent=self.centralwidget)
            self.Liste_Actions_Visiteur.setGeometry(QtCore.QRect(10, 540, 200, 90))
            self.Liste_Actions_Visiteur.setObjectName("Liste_Actions_Visiteur")

        if not hasattr(self, "Liste_Actions_Receveur"):
            self.Liste_Actions_Receveur = QtWidgets.QListWidget(parent=self.centralwidget)
            self.Liste_Actions_Receveur.setGeometry(QtCore.QRect(260, 540, 200, 90))
            self.Liste_Actions_Receveur.setObjectName("Liste_Actions_Receveur")
"""


def main() -> int:
    subprocess.run([str(VENV_PYUIC), str(UI_FILE), "-o", str(OUT_FILE)], check=True)

    content = OUT_FILE.read_text(encoding="utf-8")
    anchor = "        self.retranslateUi(Tableau)"
    if anchor not in content:
        raise RuntimeError("Point d'ancrage retranslateUi introuvable dans ui_tableau4.py")

    if "Liste_Actions_Visiteur" not in content:
        content = content.replace(anchor, EXTRA_LISTS + "\n" + anchor, 1)
        OUT_FILE.write_text(content, encoding="utf-8")

    print(f"UI générée et patchée : {OUT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
