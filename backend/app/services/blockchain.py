import json
import os
from typing import Optional, Dict, Any
from web3 import Web3
from ..config import settings

_w3: Optional[Web3] = None
_contract = None


def get_web3() -> Web3:
    global _w3
    if _w3 is None:
        _w3 = Web3(Web3.HTTPProvider(settings.ETHEREUM_RPC_URL))
    return _w3


def get_contract():
    global _contract
    if _contract is None and settings.CONTRACT_ADDRESS:
        w3 = get_web3()
        abi_path = os.path.join(os.path.dirname(__file__), "../../../blockchain/abi/Signacte.json")
        if os.path.exists(abi_path):
            with open(abi_path) as f:
                abi = json.load(f)
            _contract = w3.eth.contract(
                address=Web3.to_checksum_address(settings.CONTRACT_ADDRESS),
                abi=abi,
            )
    return _contract


def anchor_act_on_blockchain(
    act_reference: str,
    act_hash: str,
    huissier_address: str,
    partie_address: str,
) -> Optional[Dict[str, Any]]:
    """
    Ancre un acte sur la blockchain.
    Enregistre : référence, hash SHA-256, adresses des parties, timestamp.
    Retourne les détails de la transaction ou None si blockchain non disponible.
    """
    w3 = get_web3()
    contract = get_contract()

    if not contract:
        # Mode dégradé : blockchain non configurée
        return None

    account = w3.eth.accounts[0]
    tx = contract.functions.anchorAct(
        act_reference,
        act_hash,
        huissier_address or account,
        partie_address or account,
    ).build_transaction({
        "from": account,
        "nonce": w3.eth.get_transaction_count(account),
        "gas": 200000,
        "gasPrice": w3.eth.gas_price,
    })
    tx_hash = w3.eth.send_transaction(tx)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=60)

    return {
        "tx_hash": receipt["transactionHash"].hex(),
        "block_number": receipt["blockNumber"],
        "block_hash": receipt["blockHash"].hex(),
        "gas_used": receipt["gasUsed"],
        "status": "confirmed" if receipt["status"] == 1 else "failed",
    }


def verify_act_on_blockchain(act_reference: str) -> Optional[Dict[str, Any]]:
    """Vérifie et récupère les données d'un acte depuis la blockchain."""
    contract = get_contract()
    if not contract:
        return None
    result = contract.functions.getAct(act_reference).call()
    return {
        "act_hash": result[0],
        "huissier_address": result[1],
        "partie_address": result[2],
        "timestamp": result[3],
        "exists": result[4],
    }


def is_blockchain_available() -> bool:
    try:
        w3 = get_web3()
        return w3.is_connected()
    except Exception:
        return False
