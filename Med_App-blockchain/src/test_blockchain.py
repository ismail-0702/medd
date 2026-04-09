import os
import hashlib
import json
from web3 import Web3
from blockchain import BlockchainManager

# --- CONFIGURATION DE TEST (À adapter à ton Ganache) ---
# Utilise une des adresses et clés privées affichées dans Ganache
TEST_PROVIDER_URL = "http://127.0.0.1:7545"
TEST_AGENT_ADDRESS = "0x..."  # Remplace par une adresse Ganache
TEST_AGENT_PRIVATE_KEY = "0x..." # Sa clé privée correspondante
TEST_CONTRACT_ADDRESS = " 0x5FbDB2315678afecb367f032d93F642f64180aa3" # L'adresse du contrat déployé

def create_test_pdf():
    """Crée un fichier factice pour simuler un rapport médical."""
    test_pdf_path = "test_medical_report.pdf"
    content = "Rapport Médical Confidentiel\nPatient: John Doe\nDiagnostic: Stable"
    with open(test_pdf_path, 'w') as f:
        f.write(content)
    return test_pdf_path

def test_blockchain_verification():
    """Test le cycle complet de vérification pour un Agent."""
    print("\n" + "="*50)
    print("🚀 TEST DE VÉRIFICATION BLOCKCHAIN - MODE AGENT")
    print("="*50)

    # 1. Création du fichier de test
    print("\n[1] Préparation du document...")
    pdf_path = create_test_pdf()
    print(f"    Document créé : {pdf_path}")

    # 2. Initialisation du Manager
    # Assure-toi que medical_abi.json est présent dans le même dossier
    manager = BlockchainManager(
        web3_provider=TEST_PROVIDER_URL,
        contract_address=TEST_CONTRACT_ADDRESS,
        contract_abi_path="medical_abi.json"
    )

    # 3. Calcul de l'empreinte locale (Hash)
    print("\n[2] Calcul de l'empreinte numérique (Hash SHA-256)...")
    pdf_hash = manager.hash_pdf(pdf_path)
    report_id = manager.generate_report_id(pdf_hash)
    print(f"    Hash du PDF : {pdf_hash}")
    print(f"    ID généré   : {report_id}")

    # 4. Connexion et Authentification
    print("\n[3] Connexion au réseau Blockchain...")
    if not manager.connect_to_blockchain():
        print("    ❌ Erreur : Impossible de se connecter au nœud RPC.")
        return

    # 5. Simulation de la vérification par l'Agent
    # On utilise l'adresse de l'agent pour satisfaire le 'onlyAgent' du contrat
    print(f"\n[4] Tentative de vérification par l'Agent : {TEST_AGENT_ADDRESS}")
    
    try:
        # On appelle la fonction de blockchain.py qui contient le .call({'from': agent_address})
        result = manager.verify_report(pdf_path, report_id, TEST_AGENT_ADDRESS)

        if result == "VALID":
            print("\n✅ SUCCÈS : Le document est authentique et certifié sur la Blockchain.")
        elif result == "MODIFIED":
            print("\n❌ ALERTE : Le document ne correspond pas à la version enregistrée !")
        else:
            print("\n⚠️ RÉSULTAT : Document introuvable ou Accès refusé.")
            print("    (Note : Vérifiez que l'adresse de l'agent est autorisée dans le contrat)")

    except Exception as e:
        print(f"\n❌ ERREUR LORS DE L'APPEL : {e}")

    # 6. Nettoyage
    print("\n[5] Nettoyage des fichiers temporaires...")
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
        print("    Fichier de test supprimé.")

    print("\n" + "="*50)
    print("🏁 Fin du test d'intégration.")
    print("="*50)

if __name__ == "__main__":
    test_blockchain_verification()