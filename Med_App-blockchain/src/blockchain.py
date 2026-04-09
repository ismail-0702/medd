import hashlib
import json
import os
from typing import Optional
from web3 import Web3

# Configuration par défaut pour ton environnement EMSI / Hardhat
DEFAULT_PROVIDER = "http://127.0.0.1:8545"
DEFAULT_CONTRACT = "0x5FbDB2315678afecb367f032d93F642f64180aa3"
# Clé privée Account #0 de Hardhat
PRIVATE_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"

def connect_to_blockchain(provider_url=DEFAULT_PROVIDER, contract_address=DEFAULT_CONTRACT, abi_path=None):
    """Initialise la connexion et le contrat."""
    try:
        w3 = Web3(Web3.HTTPProvider(provider_url))
        if not w3.is_connected():
            return None, None

        contract = None
        if abi_path and os.path.exists(abi_path):
            with open(abi_path, "r", encoding="utf-8") as f:
                artifact = json.load(f)
                # Correction Recommandation 2 : Extraction de l'ABI
                abi = artifact.get("abi", artifact)
            
            contract = w3.eth.contract(address=w3.to_checksum_address(contract_address), abi=abi)
            
        return w3, contract
    except Exception as e:
        print(f"Erreur de connexion : {e}")
        return None, None

def hash_pdf(file_path: str) -> Optional[str]:
    """Calcule le hash SHA256 du PDF."""
    if not os.path.exists(file_path): return None
    with open(file_path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()

def publish_report(file_path, patient_name, patient_age, w3, contract):
    """Publie le rapport avec signature manuelle (Recommandation 3)."""
    try:
        pdf_hash = hash_pdf(file_path)
        report_id = hashlib.sha256(pdf_hash.encode()).hexdigest()
        cid = "QmManualUpload" # Simulation IPFS
        patient_hash = hashlib.sha256(f"{patient_name}{patient_age}".encode()).hexdigest()

        if not w3 or not contract:
            print("Erreur : Web3 ou Contrat non initialisé")
            return False

        # Conversion des données
        report_id_bytes = Web3.to_bytes(hexstr=report_id)
        pdf_hash_bytes = Web3.to_bytes(hexstr=pdf_hash)
        patient_hash_bytes = Web3.to_bytes(hexstr=patient_hash)

        # Configuration du compte Hardhat
        account = w3.eth.account.from_key(PRIVATE_KEY)

        # Construction de la transaction (Remplace .transact())
        tx = contract.functions.publishReport(
            report_id_bytes, pdf_hash_bytes, cid, patient_hash_bytes
        ).build_transaction({
            'from': account.address,
            'nonce': w3.eth.get_transaction_count(account.address),
            'gas': 2000000,
            'gasPrice': w3.eth.gas_price
        })

        # Signature et envoi
        signed_tx = w3.eth.account.sign_transaction(tx, private_key=PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.status == 1

    except Exception as e:
        print(f"Erreur publication : {e}")
        return False

def verify_report(file_path, report_id, w3, contract):
    """Vérifie le rapport sur la blockchain."""
    try:
        current_hash = hash_pdf(file_path)
        report_id_bytes = Web3.to_bytes(hexstr=report_id)
        
        # On spécifie 'from' pour passer les modifiers du contrat
        addr = w3.eth.account.from_key(PRIVATE_KEY).address
        stored_data = contract.functions.getReport(report_id_bytes).call({'from': addr})
        
        stored_pdf_hash = Web3.to_hex(stored_data[1])
        return "VALID" if current_hash.lower() == stored_pdf_hash.lower() else "MODIFIED"
    except Exception as e:
        print(f"Erreur vérification : {e}")
        return "ERROR"