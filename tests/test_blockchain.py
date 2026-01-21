"""
Tests for blockchain module
"""
import pytest
import json
from pathlib import Path
from src.blockchain import CVEBlockchain, CVERecord, Block


class TestCVERecord:
    """Test suite for CVERecord dataclass"""
    
    def test_cve_record_creation(self):
        """Test creating CVE record"""
        record = CVERecord(
            cve_id="CVE-2023-1234",
            cvss_score=7.5,
            epss_score=0.85,
            exploitability_score=3.6,
            priority_level="HIGH",
            prediction_confidence=0.92,
            risk_assessment="Critical vulnerability"
        )
        assert record.cve_id == "CVE-2023-1234"
        assert record.priority_level == "HIGH"
    
    def test_cve_record_to_dict(self):
        """Test converting record to dict"""
        record = CVERecord(
            cve_id="CVE-2023-1234",
            cvss_score=7.5,
            epss_score=0.85,
            exploitability_score=3.6,
            priority_level="HIGH",
            prediction_confidence=0.92,
            risk_assessment="Critical vulnerability"
        )
        record_dict = record.to_dict()
        assert isinstance(record_dict, dict)
        assert 'cve_id' in record_dict


class TestBlock:
    """Test suite for Block dataclass"""
    
    def test_block_creation(self):
        """Test creating block"""
        block = Block(
            index=0,
            timestamp="2024-01-01T00:00:00",
            cve_records=[],
            previous_hash="0"
        )
        assert block.index == 0
        assert isinstance(block.cve_records, list)
    
    def test_block_calculate_hash(self):
        """Test hash calculation"""
        block = Block(
            index=0,
            timestamp="2024-01-01T00:00:00",
            cve_records=[],
            previous_hash="0"
        )
        hash1 = block.calculate_hash()
        assert isinstance(hash1, str)
        assert len(hash1) == 64  # SHA-256 hex string


class TestCVEBlockchain:
    """Test suite for CVEBlockchain"""
    
    @pytest.fixture
    def blockchain(self, tmp_path):
        """Create blockchain instance with temporary directory"""
        return CVEBlockchain(data_dir=str(tmp_path / "blockchain"))
    
    def test_blockchain_initialization(self, blockchain):
        """Test blockchain initialization"""
        assert blockchain is not None
        chain = blockchain.get_chain_summary()
        assert 'total_blocks' in chain
    
    def test_add_cve_record(self, blockchain):
        """Test adding CVE record"""
        blockchain.add_cve_record(
            cve_id="CVE-2024-0001",
            cvss_score=8.5,
            epss_score=0.90,
            exploitability_score=3.8,
            priority_level="CRITICAL",
            prediction_confidence=0.95,
            risk_assessment="Critical vulnerability"
        )
        all_records = blockchain.get_all_records()
        assert len(all_records) > 0
    
    def test_create_block(self, blockchain):
        """Test creating block"""
        # Add a record first
        blockchain.add_cve_record(
            cve_id="CVE-2024-0002",
            cvss_score=7.0,
            epss_score=0.75,
            exploitability_score=3.2,
            priority_level="HIGH",
            prediction_confidence=0.88,
            risk_assessment="High priority"
        )
        
        # Create block
        block_hash = blockchain.create_block()
        assert isinstance(block_hash, str)
        assert len(block_hash) == 64
    
    def test_verify_chain(self, blockchain):
        """Test chain verification"""
        # Add some records and create blocks
        for i in range(3):
            blockchain.add_cve_record(
                cve_id=f"CVE-2024-000{i}",
                cvss_score=7.0 + i,
                epss_score=0.75 + (i * 0.05),
                exploitability_score=3.2,
                priority_level="HIGH",
                prediction_confidence=0.88,
                risk_assessment=f"Vulnerability {i}"
            )
            blockchain.create_block()
        
        # Verify chain
        is_valid, errors = blockchain.verify_chain()
        assert isinstance(is_valid, bool)
        assert isinstance(errors, list)
    
    def test_get_cve_history(self, blockchain):
        """Test getting CVE history"""
        cve_id = "CVE-2024-0010"
        blockchain.add_cve_record(
            cve_id=cve_id,
            cvss_score=6.5,
            epss_score=0.70,
            exploitability_score=3.0,
            priority_level="MEDIUM",
            prediction_confidence=0.85,
            risk_assessment="Medium priority"
        )
        blockchain.create_block()
        
        history = blockchain.get_cve_history(cve_id)
        assert isinstance(history, list)
    
    def test_get_chain_summary(self, blockchain):
        """Test getting chain summary"""
        summary = blockchain.get_chain_summary()
        assert 'total_blocks' in summary
        assert 'total_records' in summary
        assert isinstance(summary, dict)
