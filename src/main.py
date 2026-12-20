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
        if not hasattr(self, "derniereAction") or self.derniereAction is None:
            self.derniereAction = QtWidgets.QLabel(self)
            self.derniereAction.hide()
        if not hasattr(self, "Liste_Actions") or self.Liste_Actions is None:
            self.Liste_Actions = QtWidgets.QListWidget(self)
            self.Liste_Actions.hide()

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

        # Continuité du match et temps depuis le dernier but (en secondes)
        self.temps_restant = 0
        self.offset_periode_sec = 0
        self.temps_cumule_match = 0
        self.dernier_but_visiteur_sec = None
        self.dernier_but_receveur_sec = None

        # Pile d'annulation (undo) complète
        self.historique_etats = []

        # Images initiales via resource_path()
        self.afficheballon()
        self.maj_minuterie()
        self._rafraichir_temps_depuis_but()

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

    def _synchroniser_temps_cumule(self):
        self.temps_cumule_match = max(0, int(self.offset_periode_sec)) + max(0, int(self.temps_restant))

    @staticmethod
    def _formater_mm_ss(secondes):
        if secondes is None:
            return "--:--"
        sec_int = max(0, int(secondes))
        mins, secs = divmod(sec_int, 60)
        return f"{mins:02d}:{secs:02d}"

    def _rafraichir_temps_depuis_but(self):
        if self.dernier_but_visiteur_sec is None:
            txt_vis = "--:--"
        else:
            txt_vis = self._formater_mm_ss(self.temps_cumule_match - self.dernier_but_visiteur_sec)

        if self.dernier_but_receveur_sec is None:
            txt_rec = "--:--"
        else:
            txt_rec = self._formater_mm_ss(self.temps_cumule_match - self.dernier_but_receveur_sec)

        for nom_vis in ("tpsecoule2butsVisiteur", "Temps_Dernier_But_Visiteur"):
            widget = getattr(self, nom_vis, None)
            if widget is not None and hasattr(widget, "setText"):
                widget.setText(txt_vis)

        for nom_rec in ("tpsecoule2butsReceveur", "Temps_Dernier_But_Receveur"):
            widget = getattr(self, nom_rec, None)
            if widget is not None and hasattr(widget, "setText"):
                widget.setText(txt_rec)

    def initialiser(self):
        print("INIT 1", self.nomRec, self.nomVis, self.nodemie, flush=True)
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
        self._synchroniser_temps_cumule()
        self.maj_minuterie()
       # self._rafraichir_temps_depuis_but()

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
            self.offset_periode_sec = 0
            self.temps_cumule_match = 0
            self.dernier_but_visiteur_sec = None
            self.dernier_but_receveur_sec = None
            self.historique_etats = []
            self.derniereAction.setText("")

        equipe_debut = self.nomRec if self.ballon else self.nomVis
        self.message.append(f"{equipe_debut}\tdébute la demie no {self.nodemie} avec le ballon")
        self._rafraichir_listes_actions()
        self._rafraichir_temps_depuis_but()

    def ajustetempsrestant(self):
        self.temps_restant = 0
        self._synchroniser_temps_cumule()
        self.maj_minuterie()
        self._rafraichir_temps_depuis_but()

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
        duree_demie_sec = int(self.duree_demie.value()) * 60
        if self.temps_restant < duree_demie_sec:
            self.temps_restant += 1
            self._synchroniser_temps_cumule()
            self.maj_minuterie()
            self._rafraichir_temps_depuis_but()
        else:
            self.timer.stop()
            self.demarrer_minuterie.setEnabled(True)
            self.arreter_minuterie.setEnabled(False)
            self.findemie()

    def findemie(self):
        self.mesVisiteur.append(str(self.nodemie))
        self.mesReceveur.append(str(self.nodemie))

        # Conserver la continuité du temps cumulé sur le match complet
        duree_ecoulee_demie = max(int(self.temps_restant), int(self.duree_demie.value()) * 60)
        self.offset_periode_sec += duree_ecoulee_demie
        self.temps_restant = 0
        self._synchroniser_temps_cumule()

        self.maj_minuterie()
        self._rafraichir_temps_depuis_but()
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
    def _capturer_etat(self):
        return {
            "message": list(self.message),
            "mesVisiteur": list(self.mesVisiteur),
            "mesReceveur": list(self.mesReceveur),
            "ballon": self.ballon,
            "derniere_action": self.derniereAction.text(),
            "but_vis": self.ButVisiteur.value(),
            "tir_vis": self.TirVisiteur.value(),
            "perte_vis": self.PerteVisiteur.value(),
            "but_rec": self.ButReceveur.value(),
            "tir_rec": self.TirReceveur.value(),
            "perte_rec": self.PerteReceveur.value(),
            "dernier_but_vis": self.dernier_but_visiteur_sec,
            "dernier_but_rec": self.dernier_but_receveur_sec,
            "g1_rec": self.gardien1Receveur.isChecked(),
            "g2_rec": self.gardien2Receveur.isChecked(),
            "g1_vis": self.gardien1Visiteur.isChecked(),
            "g2_vis": self.gardien2Visiteur.isChecked(),
        }

    def _restaurer_etat(self, etat):
        self.message = list(etat["message"])
        self.mesVisiteur = list(etat["mesVisiteur"])
        self.mesReceveur = list(etat["mesReceveur"])
        self.ballon = etat["ballon"]
        self.derniereAction.setText(etat["derniere_action"])

        self.ButVisiteur.display(etat["but_vis"])
        self.TirVisiteur.display(etat["tir_vis"])
        self.PerteVisiteur.display(etat["perte_vis"])
        self.ButReceveur.display(etat["but_rec"])
        self.TirReceveur.display(etat["tir_rec"])
        self.PerteReceveur.display(etat["perte_rec"])

        self.dernier_but_visiteur_sec = etat["dernier_but_vis"]
        self.dernier_but_receveur_sec = etat["dernier_but_rec"]

        self.gardien1Receveur.setChecked(etat["g1_rec"])
        self.gardien2Receveur.setChecked(etat["g2_rec"])
        self.gardien1Visiteur.setChecked(etat["g1_vis"])
        self.gardien2Visiteur.setChecked(etat["g2_vis"])

        self.afficheballon()
        self._rafraichir_listes_actions()
        self._rafraichir_temps_depuis_but()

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
            if not self.historique_etats:
                return
            etat_precedent = self.historique_etats.pop()
            self._restaurer_etat(etat_precedent)
            return

        # Sauvegarder l'état complet avant d'appliquer l'action
        self.historique_etats.append(self._capturer_etat())

        self.nodemie = int(self.noDemie.value())
        nomequipe = self.nomRec if self.ballon else self.nomVis
        moment = f"\t({self.nodemie}  {self.dizmin}{self.unimin}:{self.dizsec}{self.unisec})"
        texte_action = f"{bouton}\tpar\t{nomequipe}{moment}"
        self.message.append(texte_action)
        self.derniereAction.setText(texte_action)
        self._rafraichir_listes_actions()

        self._synchroniser_temps_cumule()
        if bouton == "BUT":
            if nomequipe == self.nomVis:
                self.dernier_but_visiteur_sec = self.temps_cumule_match
                self.ButVisiteur.display(self.ButVisiteur.value() + 1)
                self.mesVisiteur.append(bouton)
            else:
                self.dernier_but_receveur_sec = self.temps_cumule_match
                self.ButReceveur.display(self.ButReceveur.value() + 1)
                self.mesReceveur.append(bouton)
        elif bouton == "TIR":
            if nomequipe == self.nomVis:
                self.TirVisiteur.display(self.TirVisiteur.value() + 1)
                self.mesVisiteur.append(bouton)
            else:
                self.TirReceveur.display(self.TirReceveur.value() + 1)
                self.mesReceveur.append(bouton)
        elif bouton == "PERTE":
            if nomequipe == self.nomVis:
                self.PerteVisiteur.display(self.PerteVisiteur.value() + 1)
                self.mesVisiteur.append(bouton)
            else:
                self.PerteReceveur.display(self.PerteReceveur.value() + 1)
                self.mesReceveur.append(bouton)

        self.ballon = not self.ballon
        self.afficheballon()
        self._rafraichir_temps_depuis_but()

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
        self.historique_etats.append(self._capturer_etat())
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
            parts = msg.split("\t")
            if len(parts) >= 3 and parts[1] in ("par", "pour"):
                equipe = parts[2].strip()
                if self.nomVis and equipe == self.nomVis:
                    messages_visiteur.append(f"{parts[0]}\t{parts[-1]}")
                elif self.nomRec and equipe == self.nomRec:
                    messages_receveur.append(f"{parts[0]}\t{parts[-1]}")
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
