import tkinter as tk
from tkinter import messagebox, scrolledtext
import requests
import threading
import time

# --- CONFIGURATION ---
URL_FB = "https://classconect-f1767-default-rtdb.europe-west1.firebasedatabase.app/"


class ClassConnectPro:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🛡️ ClassConnect Pro")
        self.root.geometry("400x600")
        self.root.configure(bg="#0f172a")

        self.mon_pseudo = ""
        self.ami_actuel = ""
        self.ecran_connexion()

    def vider_ecran(self):
        for w in self.root.winfo_children(): w.destroy()

    # --- 1. PAGE DE CONNEXION ---
    def ecran_connexion(self):
        self.vider_ecran()
        tk.Label(self.root, text="CONNEXION", font=("Impact", 30), bg="#0f172a", fg="#22d3ee").pack(pady=40)

        tk.Label(self.root, text="Pseudo", bg="#0f172a", fg="white").pack()
        self.ent_pseudo = tk.Entry(self.root, font=("Arial", 14))
        self.ent_pseudo.pack(pady=5)

        tk.Label(self.root, text="Mot de passe", bg="#0f172a", fg="white").pack()
        self.ent_pass = tk.Entry(self.root, font=("Arial", 14), show="*")
        self.ent_pass.pack(pady=5)

        tk.Button(self.root, text="ENTRER", command=self.login, bg="#22d3ee", width=20).pack(pady=20)

    def login(self):
        pseudo = self.ent_pseudo.get().strip()
        mdp = self.ent_pass.get().strip()

        if pseudo and mdp:
            # On enregistre l'utilisateur dans la base s'il n'existe pas
            user_data = {"pseudo": pseudo, "mdp": mdp}
            requests.patch(f"{URL_FB}/users/{pseudo}.json", json=user_data)
            self.mon_pseudo = pseudo
            self.ecran_liste_amis()
        else:
            messagebox.showerror("Erreur", "Remplis tout !")

    # --- 2. LISTE D'AMIS ---
    def ecran_liste_amis(self):
        self.vider_ecran()
        tk.Label(self.root, text=f"Salut, {self.mon_pseudo} !", font=("Arial", 12), bg="#0f172a", fg="white").pack(
            pady=10)

        tk.Label(self.root, text="Ajouter un ami (Pseudo) :", bg="#0f172a", fg="#94a3b8").pack()
        self.ent_ami = tk.Entry(self.root)
        self.ent_ami.pack()
        tk.Button(self.root, text="+ Ajouter", command=self.ajouter_ami).pack(pady=5)

        tk.Label(self.root, text="TES AMIS :", font=("Arial", 10, "bold"), bg="#0f172a", fg="#22d3ee").pack(pady=10)

        # On récupère la liste des amis
        res = requests.get(f"{URL_FB}/users/{self.mon_pseudo}/amis.json").json()
        if res:
            for ami in res:
                tk.Button(self.root, text=ami, command=lambda a=ami: self.ouvrir_prive(a), width=30).pack(pady=2)

    def ajouter_ami(self):
        ami = self.ent_ami.get().strip()
        if ami:
            requests.patch(f"{URL_FB}/users/{self.mon_pseudo}/amis/{ami}.json", json={"status": "ami"})
            self.ecran_liste_amis()

    # --- 3. CHAT PRIVÉ ---
    def ouvrir_prive(self, ami):
        self.ami_actuel = ami
        self.vider_ecran()
        tk.Label(self.root, text=f"Discussion avec {ami}", bg="#0f172a", fg="#22d3ee").pack(pady=10)

        self.chat_area = scrolledtext.ScrolledText(self.root, height=20, bg="#1e293b", fg="white")
        self.chat_area.pack(fill="both", padx=10)

        self.msg_entry = tk.Entry(self.root)
        self.msg_entry.pack(fill="x", padx=10, pady=10)
        self.msg_entry.bind("<Return>", self.envoyer_prive)

        tk.Button(self.root, text="Retour", command=self.ecran_liste_amis).pack()

        threading.Thread(target=self.maj_prive, daemon=True).start()

    def envoyer_prive(self, event=None):
        msg = self.msg_entry.get()
        if msg:
            # On crée un ID de chat unique entre les deux personnes
            chat_id = "".join(sorted([self.mon_pseudo, self.ami_actuel]))
            data = {"de": self.mon_pseudo, "msg": msg}
            requests.post(f"{URL_FB}/messages_prives/{chat_id}.json", json=data)
            self.msg_entry.delete(0, tk.END)

    def maj_prive(self):
        chat_id = "".join(sorted([self.mon_pseudo, self.ami_actuel]))
        while self.ami_actuel:
            try:
                res = requests.get(f"{URL_FB}/messages_prives/{chat_id}.json").json()
                if res:
                    self.chat_area.config(state='normal')
                    self.chat_area.delete('1.0', tk.END)
                    for id in res:
                        m = res[id]
                        self.chat_area.insert(tk.END, f"{m['de']}: {m['msg']}\n")
                    self.chat_area.config(state='disabled')
                    self.chat_area.yview(tk.END)
            except:
                pass
            time.sleep(2)


if __name__ == "__main__":
    ClassConnectPro().root.mainloop()