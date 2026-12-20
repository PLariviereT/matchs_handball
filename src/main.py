import json
import math
import os
import sys
from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QMessageBox

from ui_tableau4 import Ui_Tableau


def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


class MainWindow(QtWidgets.QMainWindow, Ui_Tableau):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        # Variables de la minuterie et d'état
        self.ballon = self.debut1demieReceveur.isChecked()
        self.nodemie = int(self.noDemie.value())
        self.message = []
        self.mesVisiteur = []
        self.mesReceveur = []
        self.nomRec = ""
        self.nomVis = ""
        self.ballondemie1AuReceveur = self.ballon
        self.dizmin = 0
        self.unimin = 0
        self.dizsec = 0
        self.unisec = 0

        # Images initiales via resource_path()
        self.afficheballon()

        self.temps_restant = 0
        self.maj_minuterie()

        # Aide et version
        self.actionfonctionnement.triggered.connect(self.clicfonctionnement)
        self.actionversion.triggered.connect(self.clicversion)

        # Initialisation et durée
        self.pretadebuter.clicked.connect(self.initialiser)
        self.duree_demie.valueChanged.connect(self.ajustetempsrestant)

        # Minuterie (parentée à self)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)
        self.demarrer_minuterie.clicked.connect(self.start_timer)
        self.arreter_minuterie.clicked.connect(self.stop_timer)

        # Possession initiale
        self.debut1demieVisiteur.clicked.connect(self.afficheballon)
        self.debut1demieReceveur.clicked.connect(self.afficheballon)

        # Boutons d'action
        self.Tir.clicked.connect(self.TirProd)
        self.But.clicked.connect(self.ButProd)
        self.Perte.clicked.connect(self.PerteProd)
        self.Annuler.clicked.connect(self.AnnulerProd)

        # Changement de gardiens
        self.gardien1Receveur.clicked.connect(self.changegardien1R)
        self.gardien2Receveur.clicked.connect(self.changegardien2R)
        self.gardien1Visiteur.clicked.connect(self.changegardien1V)
        self.gardien2Visiteur.clicked.connect(self.changegardien2V)

    def initialiser(self):
        self.nomRec = self.nomReceveur.currentText()
        self.nomVis = self.nomVisiteur.currentText()
        self.nodemie = int(self.noDemie.value())
        if self.nomRec == "" or self.nomVis == "" or self.nomRec == self.nomVis:
            msg = QMessageBox(self)
            msg.setWindowTitle("Choix des noms des équipes")
            msg.setText("Il faut choisir les 2 noms d'équipes différents pour être prêt à débuter")
            msg.exec()
            self.pretadebuter.setChecked(False)
            return

        self.temps_restant = 0
        self.duree_demie_initial = 0
        self.maj_minuterie()

        for widget in (
            self.But, self.Tir, self.Perte, self.Annuler, self.demarrer_minuterie,
            self.ButVisiteur, self.TirVisiteur, self.PerteVisiteur,
            self.ButReceveur, self.TirReceveur, self.PerteReceveur,
        ):
            widget.setEnabled(True)

        self.ballondemie1AuReceveur = self.debut1demieReceveur.isChecked()
        self.ballon = self.ballondemie1AuReceveur
        self.afficheballon()

        if self.nodemie == 1:
            self.message = []
            self.mesVisiteur = []
            self.mesReceveur = []

        equipe_debut = self.nomRec if self.ballon else self.nomVis
        self.message.append(f"{equipe_debut}\tdébute la demie no {self.nodemie} avec le ballon")
        self._rafraichir_listes_actions()

    def ajustetempsrestant(self):
        self.temps_restant = 0
        self.maj_minuterie()

    def maj_minuterie(self):
        self.dizmin = math.floor(self.temps_restant / (10 * 60))
        self.unimin = math.floor((self.temps_restant - self.dizmin * 60 * 10) / 60)
        self.dizsec = math.floor((self.temps_restant - (self.dizmin * 60 * 10 + self.unimin * 60)) / 10)
        self.unisec = math.floor(self.temps_restant - (self.dizmin * 60 * 10 + self.unimin * 60 + self.dizsec * 10))
        self.dizaines_minutes.display(self.dizmin)
        self.unites_minutes.display(self.unimin)
        self.dizaines_secondes.display(self.dizsec)
        self.unites_secondes.display(self.unisec)

    def start_timer(self):
        self.timer.start(1000)
        self.demarrer_minuterie.setEnabled(False)
        self.arreter_minuterie.setEnabled(True)
        self.update_timer()

    def stop_timer(self):
        self.timer.stop()
        self.demarrer_minuterie.setEnabled(True)
        self.arreter_minuterie.setEnabled(False)

    def update_timer(self):
        if self.temps_restant < self.duree_demie.value() * 60:
            self.temps_restant += 1
            self.maj_minuterie()
        else:
            self.timer.stop()
            self.demarrer_minuterie.setEnabled(True)
            self.arreter_minuterie.setEnabled(False)
            self.findemie()

    def findemie(self):
        self.mesVisiteur.append(str(self.nodemie))
        self.mesReceveur.append(str(self.nodemie))
        self.temps_restant = 0
        self.maj_minuterie()
        self.ChangerDemie()
        msg = QMessageBox(self)
        msg.setWindowTitle("")
        msg.setText("Fin de la demie\nla durée est réinitialisée\net le numéro de demie est augmenté")
        msg.exec()

    def afficheballon(self):
        if self.ballon:
            self.ballonVisiteur.setPixmap(QtGui.QPixmap(resource_path("ballon_off.jpg")))
            self.ballonReceveur.setPixmap(QtGui.QPixmap(resource_path("ballon_on.jpg")))
        else:
            self.ballonVisiteur.setPixmap(QtGui.QPixmap(resource_path("ballon_on.jpg")))
            self.ballonReceveur.setPixmap(QtGui.QPixmap(resource_path("ballon_off.jpg")))

        # Suite de la classe MainWindow

    def AnnulerProd(self):
        self.compte("ANNULER")

    def TirProd(self):
        self.compte("TIR")

    def ButProd(self):
        self.compte("BUT")

    def PerteProd(self):
        self.compte("PERTE")

    def compte(self, bouton):
        if bouton == "ANNULER":
            if not self.message:
                return
            derniermessage = self.message.pop()
            if self.message:
                self.derniereAction.setText(self.message[-1])
            self._rafraichir_listes_actions()

            derniermessages = derniermessage.split("\t")
            dernierbouton = derniermessages[0]
            nomequipe = derniermessages[2] if len(derniermessages) > 2 else ""

            if nomequipe == self.nomRec and self.mesReceveur:
                self.mesReceveur.pop()
            elif self.mesVisiteur:
                self.mesVisiteur.pop()

            if dernierbouton.startswith("G"):
                if dernierbouton.endswith("1") and nomequipe == self.nomRec:
                    self.gardien2Receveur.setChecked(True)
                elif dernierbouton.endswith("1") and nomequipe == self.nomVis:
                    self.gardien2Visiteur.setChecked(True)
                elif dernierbouton.endswith("2") and nomequipe == self.nomRec:
                    self.gardien1Receveur.setChecked(True)
                elif dernierbouton.endswith("2") and nomequipe == self.nomVis:
                    self.gardien1Visiteur.setChecked(True)
                return

            self.ballon = not self.ballon
            self.afficheballon()
            facteur = -1
        else:
            self.nodemie = int(self.noDemie.value())
            facteur = 1
            dernierbouton = bouton
            nomequipe = self.nomRec if self.ballon else self.nomVis
            moment = f"\t({self.nodemie}  {self.dizmin}{self.unimin}:{self.dizsec}{self.unisec})"
            self.message.append(f"{bouton}\tpar\t{nomequipe}{moment}")
            self._rafraichir_listes_actions()

            self.ballon = not self.ballon
            self.afficheballon()

        compteurs = {
            "BUT": (self.ButReceveur, self.ButVisiteur, self.mesReceveur, self.mesVisiteur),
            "TIR": (self.TirReceveur, self.TirVisiteur, self.mesReceveur, self.mesVisiteur),
            "PERTE": (self.PerteReceveur, self.PerteVisiteur, self.mesReceveur, self.mesVisiteur),
        }
        if dernierbouton in compteurs:
            lcd_rec, lcd_vis, liste_rec, liste_vis = compteurs[dernierbouton]
            if nomequipe == self.nomRec:
                lcd_rec.display(lcd_rec.value() + facteur)
                if facteur == 1:
                    liste_rec.append(dernierbouton)
            else:
                lcd_vis.display(lcd_vis.value() + facteur)
                if facteur == 1:
                    liste_vis.append(dernierbouton)

    def ChangerDemie(self):
        self.nodemie = int(self.noDemie.value()) + 1
        self.noDemie.display(self.nodemie)

        if self.nodemie in (2, 4):
            self.ballon = not self.ballondemie1AuReceveur
            equipe_debut = self.nomRec if self.ballon else self.nomVis
            self.message.append(f"{equipe_debut}\tdébute la demie no {self.nodemie} avec le ballon")
        elif self.nodemie == 3:
            self.pretadebuter.setChecked(False)
            msg = QMessageBox(self)
            msg.setWindowTitle("Début surtemps")
            msg.setText("Suite au tirage au sort, ajuster la possession du ballon\tpuis cocher prêt à débuter")
            msg.exec()

        if self.nodemie > 1:
            equipes = [
                (self.nomVisiteur.currentText(), self.ButVisiteur.value(), self.TirVisiteur.value(), self.PerteVisiteur.value()),
                (self.nomReceveur.currentText(), self.ButReceveur.value(), self.TirReceveur.value(), self.PerteReceveur.value()),
            ]
            for nomequipe, but, tir, perte in equipes:
                total = (but + tir + perte) / 100
                if total > 0:
                    txt = (
                        f"{nomequipe}\t{round(but)}/{round(but / total, 1)}% "
                        f"{round(tir)}/{round(tir / total, 1)}% "
                        f"{round(perte)}/{round(perte / total, 1)}%"
                    )
                else:
                    txt = f"{nomequipe}\t0/0% 0/0% 0/0%"
                self.message.append(txt)
            self._rafraichir_listes_actions()

        if self.nodemie == 5:
            self.message.append("\t ** FIN DU MATCH **")
            self._rafraichir_listes_actions()

            nom_rec = self.nomRec.replace(" ", "_")
            nom_vis = self.nomVis.replace(" ", "_")
            nomjson = f"{nom_vis}_vs_{nom_rec}.json"
            dossier_sortie = (
                os.path.dirname(sys.executable)
                if getattr(sys, "frozen", False)
                else os.path.dirname(os.path.abspath(__file__))
            )
            chemin_json = os.path.join(dossier_sortie, nomjson)
            data = [self.message, self.mesVisiteur, self.mesReceveur]
            with open(chemin_json, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            msg = QMessageBox(self)
            msg.setWindowTitle("Fin du match")
            msg.setText(f"Le fichier {chemin_json} a été créé")
            msg.exec()

    def clicversion(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("Version")
        msg.setText("Version bêta décembre 2026\nauteur: Pierre Larivière")
        msg.exec()

    def clicfonctionnement(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("Fonctionnement")
        msg.setText("Voir le fichier lisez-moi.txt")
        msg.exec()

    def _enregistrer_gardien(self, texte_gardien: str, equipe: str, liste_equipe: list):
        moment = f"\t({self.nodemie}  {self.dizmin}{self.unimin}:{self.dizsec}{self.unisec})"
        self.message.append(f"{texte_gardien}\tpour\t{equipe}{moment}")
        self.derniereAction.setText(self.message[-1])
        self._rafraichir_listes_actions()

        liste_equipe.append(texte_gardien)

    def changegardien1R(self):
        self._enregistrer_gardien("Gardien no 1", self.nomReceveur.currentText(), self.mesReceveur)

    def changegardien2R(self):
        self._enregistrer_gardien("Gardien no 2", self.nomReceveur.currentText(), self.mesReceveur)

    def changegardien1V(self):
        self._enregistrer_gardien("Gardien no 1", self.nomVisiteur.currentText(), self.mesVisiteur)

    def changegardien2V(self):
        self._enregistrer_gardien("Gardien no 2", self.nomVisiteur.currentText(), self.mesVisiteur)

    def _rafraichir_listes_actions(self):
        """Synchronise la liste centrale et les deux listes latérales."""
        self.Liste_Actions.clear()
        self.Liste_Actions.addItems(self.message)

        messages_visiteur = []
        messages_receveur = []

        for msg in self.message:
            # Messages d'actions / gardiens au format : "<ACTION>\tpar\t<EQUIPE>\t(...)"
            # ou "<Gardien no X>\tpour\t<EQUIPE>\t(...)"
            parts = msg.split("\t")
            #if "débute" in msg:
            #    return
            if len(parts) >= 3 and parts[1] in ("par", "pour"):
                equipe = parts[2].strip()
                if self.nomVis and equipe == self.nomVis:
                    messages_visiteur.append(f"{parts[0]}\t{parts[-1]}")
                elif self.nomRec and equipe == self.nomRec:
                    messages_receveur.append(f"{parts[0]}\t{parts[-1]}")

            # Messages de statistiques de fin de demie au format : "<EQUIPE>\t0/0% ..."
            elif "\t" in msg:
                equipe = msg.split("\t", 1)[0].strip()
                if self.nomVis and equipe == self.nomVis:
                    messages_visiteur.append(msg)
                elif self.nomRec and equipe == self.nomRec:
                    messages_receveur.append(msg)

        self.Liste_Actions_Visiteur.clear()
        self.Liste_Actions_Visiteur.addItems(messages_visiteur)

        self.Liste_Actions_Receveur.clear()
        self.Liste_Actions_Receveur.addItems(messages_receveur)

def main():
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
