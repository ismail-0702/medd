// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract MedicalReportRegistry {
    address public admin;
    
    struct Report {
        bytes32 reportId;
        bytes32 pdfHash;
        string cid;
        bytes32 patientHash;
        address doctor;
        uint256 timestamp;
    }

    mapping(bytes32 => Report) private reports;
    mapping(address => bool) public authorizedAgents;

    event ReportPublished(bytes32 indexed reportId, address indexed doctor);

    constructor() {
        admin = msg.sender;
        authorizedAgents[msg.sender] = true; // L'admin est agent par défaut
    }

    modifier onlyAdmin() {
        require(msg.sender == admin, "Seul l'admin peut autoriser des agents");
        _;
    }

    modifier onlyAgent() {
        require(authorizedAgents[msg.sender], "Acces refuse : Vous n'etes pas un agent autorise");
        _;
    }

    function addAgent(address _agent) public onlyAdmin {
        authorizedAgents[_agent] = true;
    }

    function publishReport(bytes32 _reportId, bytes32 _pdfHash, string memory _cid, bytes32 _patientHash) public {
        require(reports[_reportId].reportId == bytes32(0), "Ce rapport existe deja");
        reports[_reportId] = Report(_reportId, _pdfHash, _cid, _patientHash, msg.sender, block.timestamp);
        emit ReportPublished(_reportId, msg.sender);
    }

    function getReport(bytes32 _reportId) public view onlyAgent returns (bytes32, bytes32, string memory, bytes32, address, uint256) {
        Report memory r = reports[_reportId];
        require(r.reportId != bytes32(0), "Rapport introuvable");
        return (r.reportId, r.pdfHash, r.cid, r.patientHash, r.doctor, r.timestamp);
    }
}