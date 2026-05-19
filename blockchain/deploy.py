"""
Script de déploiement du smart contract Signacte sur Ganache (ou tout réseau EVM).
Usage : python deploy.py [--rpc http://localhost:8545]
"""
import json
import os
import sys
import argparse
from web3 import Web3
from solcx import compile_source, install_solc

SOLIDITY_VERSION = "0.8.19"
CONTRACT_PATH = os.path.join(os.path.dirname(__file__), "contracts/Signacte.sol")
ABI_PATH = os.path.join(os.path.dirname(__file__), "abi/Signacte.json")


def compile_contract():
    install_solc(SOLIDITY_VERSION)
    with open(CONTRACT_PATH) as f:
        source = f.read()
    compiled = compile_source(
        source,
        output_values=["abi", "bin"],
        solc_version=SOLIDITY_VERSION,
    )
    contract_id = "<stdin>:Signacte"
    return compiled[contract_id]["abi"], compiled[contract_id]["bin"]


def deploy(rpc_url: str):
    w3 = Web3(Web3.HTTPProvider(rpc_url))
    if not w3.is_connected():
        print(f"[ERREUR] Impossible de se connecter à {rpc_url}", file=sys.stderr)
        sys.exit(1)

    print(f"[OK] Connecté à {rpc_url} — réseau ID {w3.eth.chain_id}")

    abi, bytecode = compile_contract()
    print("[OK] Contrat compilé")

    account = w3.eth.accounts[0]
    contract = w3.eth.contract(abi=abi, bytecode=bytecode)
    tx_hash = contract.constructor().transact({"from": account, "gas": 2000000})
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

    address = receipt["contractAddress"]
    print(f"[OK] Contrat déployé à l'adresse : {address}")
    print(f"     Transaction hash        : {receipt['transactionHash'].hex()}")
    print(f"     Block                   : {receipt['blockNumber']}")
    print(f"     Gas consommé            : {receipt['gasUsed']}")

    # Écriture de l'ABI compilé (au cas où il diffère du fichier statique)
    with open(ABI_PATH, "w") as f:
        json.dump(abi, f, indent=2)
    print(f"[OK] ABI mis à jour dans {ABI_PATH}")

    print("\n>>> Ajoutez dans backend/.env :")
    print(f"CONTRACT_ADDRESS={address}")

    return address


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rpc", default=os.getenv("ETHEREUM_RPC_URL", "http://localhost:8545"))
    args = parser.parse_args()
    deploy(args.rpc)
