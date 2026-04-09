import customtkinter as ctk
import os
from tkinter import filedialog, messagebox
from web3 import Web3
# On importe les fonctions directement puisque tu n'as plus de classe dans blockchain.py
from blockchain import connect_to_blockchain, verify_report 

# --- CONFIGURATION EMSI / HARDHAT ---
AGENT_PRIVATE_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80" 
CONTRACT_ADDRESS = "0x5FbDB2315678afecb367f032d93F642f64180aa3"
PROVIDER_URL = "http://127.0.0.1:8545" # Port par défaut de Hardhat
ABI_PATH = "./artifacts/contracts/MedicalReportRegistry.sol/MedicalReportRegistry.json"

class AgentApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Med App - Vérificateur Agent (Accès Sécurisé)")
        self.geometry("650x550")

        # Connexion initiale
        self.w3, self.contract = connect_to_blockchain(
            provider_url=PROVIDER_URL,
            contract_address=CONTRACT_ADDRESS,
            abi_path=ABI_PATH
        )

        if not self.w3:
            messagebox.showerror("Erreur", "Connexion à Hardhat impossible !")
        
        self.agent_account = self.w3.eth.account.from_key(AGENT_PRIVATE_KEY)
        self.setup_ui()

    def setup_ui(self):
        # Indicateur d'identité
        addr_short = f"{self.agent_account.address[:8]}...{self.agent_account.address[-6:]}"
        ctk.CTkLabel(self, text=f"Statut : Agent Authentifié ({addr_short})", 
                      text_color="#27AE60", font=("Arial", 12, "bold")).pack(pady=10)

        ctk.CTkLabel(self, text="🛡️ Système de Vérification d'Intégrité", 
                      font=("Arial", 22, "bold")).pack(pady=20)

        # Zone Fichier
        self.btn_file = ctk.CTkButton(self, text="📁 Sélectionner le PDF Patient", command=self.select_pdf)
        self.btn_file.pack(pady=15)
        self.lbl_file = ctk.CTkLabel(self, text="Aucun fichier chargé", font=("Arial", 11, "italic"))
        self.lbl_file.pack()

        # Zone ID
        ctk.CTkLabel(self, text="Identifiant du rapport (Report ID) :").pack(pady=(20,0))
        self.ent_id = ctk.CTkEntry(self, width=450, placeholder_text="Copier le Hash SHA256 ici")
        self.ent_id.pack(pady=10)

        # Action
        self.btn_run = ctk.CTkButton(self, text="VÉRIFIER L'AUTHENTICITÉ", 
                                      height=45, fg_color="#1F618D", command=self.run)
        self.btn_run.pack(pady=30)

        self.console = ctk.CTkTextbox(self, height=120, width=550)
        self.console.pack(pady=10)

    def select_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if path:
            self.pdf_path = path
            self.lbl_file.configure(text=os.path.basename(path))

    def run(self):
        report_id = self.ent_id.get().strip()
        if not hasattr(self, 'pdf_path') or not report_id:
            messagebox.showwarning("Manquant", "Merci de fournir le PDF et l'ID du rapport.")
            return

        self.console.delete("0.0", "end")
        self.console.insert("end", "> Interrogation de la blockchain...\n")
        
        # Appel de la fonction corrigée dans blockchain.py
        result = verify_report(self.pdf_path, report_id, self.w3, self.contract)
        
        if result == "VALID":
            self.console.insert("end", "✅ VERDICT : DOCUMENT VALIDE.\n")
            messagebox.showinfo("Succès", "L'intégrité du document est confirmée par la Blockchain.")
        elif result == "MODIFIED":
            self.console.insert("end", "❌ VERDICT : DOCUMENT FALSIFIÉ !\n")
            messagebox.showerror("Alerte", "Le contenu du PDF a été modifié après sa publication !")
        else:
            self.console.insert("end", "⚠️ VERDICT : ERREUR. Vérifiez l'ID ou votre connexion.\n")

if __name__ == "__main__":
    app = AgentApp()
    app.mainloop()