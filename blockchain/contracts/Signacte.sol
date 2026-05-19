// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/**
 * @title Signacte
 * @notice Registre immuable des significations d'actes d'huissier de justice.
 *         Chaque acte signifié est ancré avec son hash SHA-256, les adresses
 *         des parties et un horodatage inviolable.
 */
contract Signacte {

    struct ActRecord {
        string  actHash;          // SHA-256 de l'acte + documents
        address huissierAddress;  // Adresse Ethereum de l'huissier
        address partieAddress;    // Adresse Ethereum de la partie
        uint256 timestamp;        // Bloc timestamp (Unix)
        bool    exists;
    }

    // Référence acte => enregistrement
    mapping(string => ActRecord) private _acts;

    // Liste ordonnée des références pour itération
    string[] private _actReferences;

    // Propriétaire du contrat (autorité de gestion)
    address public immutable owner;

    event ActAnchored(
        string indexed actReference,
        string actHash,
        address indexed huissierAddress,
        address indexed partieAddress,
        uint256 timestamp
    );

    modifier onlyOwner() {
        require(msg.sender == owner, "Signacte: non autorise");
        _;
    }

    modifier actNotExists(string calldata reference) {
        require(!_acts[reference].exists, "Signacte: acte deja ancre");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    /**
     * @notice Ancre un acte sur la blockchain.
     * @param reference  Référence unique de l'acte (ex: SIG-20240101-ABCD1234)
     * @param actHash    Hash SHA-256 (hex string sans 0x) de l'acte + documents
     * @param huissier   Adresse Ethereum de l'huissier signifiant
     * @param partie     Adresse Ethereum de la partie destinataire
     */
    function anchorAct(
        string calldata reference,
        string calldata actHash,
        address huissier,
        address partie
    ) external actNotExists(reference) {
        require(bytes(reference).length > 0, "Signacte: reference vide");
        require(bytes(actHash).length == 64, "Signacte: hash invalide (SHA-256 attendu)");

        _acts[reference] = ActRecord({
            actHash:         actHash,
            huissierAddress: huissier,
            partieAddress:   partie,
            timestamp:       block.timestamp,
            exists:          true
        });

        _actReferences.push(reference);

        emit ActAnchored(reference, actHash, huissier, partie, block.timestamp);
    }

    /**
     * @notice Récupère les données d'un acte ancré.
     * @return actHash          Hash SHA-256 de l'acte
     * @return huissierAddress  Adresse de l'huissier
     * @return partieAddress    Adresse de la partie
     * @return timestamp        Horodatage Unix de l'ancrage
     * @return exists           Indique si l'acte existe
     */
    function getAct(string calldata reference)
        external
        view
        returns (
            string memory actHash,
            address huissierAddress,
            address partieAddress,
            uint256 timestamp,
            bool exists
        )
    {
        ActRecord storage record = _acts[reference];
        return (
            record.actHash,
            record.huissierAddress,
            record.partieAddress,
            record.timestamp,
            record.exists
        );
    }

    /**
     * @notice Vérifie l'intégrité d'un acte en comparant son hash.
     * @param reference  Référence de l'acte
     * @param hashToVerify Hash à comparer
     * @return true si le hash correspond à celui ancré
     */
    function verifyActIntegrity(string calldata reference, string calldata hashToVerify)
        external
        view
        returns (bool)
    {
        ActRecord storage record = _acts[reference];
        if (!record.exists) return false;
        return keccak256(bytes(record.actHash)) == keccak256(bytes(hashToVerify));
    }

    /**
     * @notice Retourne le nombre total d'actes ancrés.
     */
    function getTotalActs() external view returns (uint256) {
        return _actReferences.length;
    }

    /**
     * @notice Retourne la référence d'un acte par son index.
     */
    function getActReferenceByIndex(uint256 index) external view returns (string memory) {
        require(index < _actReferences.length, "Signacte: index hors limites");
        return _actReferences[index];
    }
}
