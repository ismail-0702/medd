import { ethers } from "ethers";
import * as fs from "fs";
import * as path from "path";
import { fileURLToPath } from "url";

// Correction pour simuler __dirname en mode ESM
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

async function main() {
  console.log("🚀 Déploiement du contrat MedicalReportRegistry...");

  // 1. Connexion au nœud local (npx hardhat node doit tourner !)
  const provider = new ethers.JsonRpcProvider("http://127.0.0.1:8545");

  // 2. TA CLÉ PRIVÉE (Vérifie bien qu'elle correspond à l'Account #0 de ton terminal)
  const privateKey = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"; 
  const wallet = new ethers.Wallet(privateKey, provider);

  // 3. Chargement de l'artéfact (ABI et Bytecode)
  const artifactPath = path.resolve(__dirname, "../artifacts/contracts/MedicalReportRegistry.sol/MedicalReportRegistry.json");
  
  if (!fs.existsSync(artifactPath)) {
    throw new Error(`❌ Fichier introuvable : ${artifactPath}. As-tu lancé 'npx hardhat compile' ?`);
  }

  const artifact = JSON.parse(fs.readFileSync(artifactPath, "utf8"));

  // 4. Déploiement
  const factory = new ethers.ContractFactory(artifact.abi, artifact.bytecode, wallet);
  
  console.log("⏳ Envoi de la transaction de déploiement...");
  const contract = await factory.deploy();
  
  await contract.waitForDeployment();
  const address = await contract.getAddress();

  console.log("--------------------------------------------------");
  console.log("✅ CONTRAT DÉPLOYÉ AVEC SUCCÈS !");
  console.log("📍 ADRESSE DU CONTRAT :", address);
  console.log("--------------------------------------------------");
}

main().catch((error) => {
  console.error("❌ Erreur de déploiement :", error);
  process.exitCode = 1;
});