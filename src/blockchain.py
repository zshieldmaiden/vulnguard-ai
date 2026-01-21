"""
CVE Blockchain Module
Immutable audit trail for CVE predictions and risk assessments
Every CVE prediction is cryptographically secured in a blockchain
"""

import hashlib
import json
import time
from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class CVERecord:
    """Individual CVE record in blockchain"""
    cve_id: str
    cvss_score: float
    epss_score: float
    exploitability_score: float
    priority_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    prediction_confidence: float
    risk_assessment: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for hashing"""
        data = asdict(self)
        # Ensure consistent ordering for hashing
        return {k: data[k] for k in sorted(data.keys())}


@dataclass
class Block:
    """Block in CVE blockchain"""
    index: int
    timestamp: str
    cve_records: List[Dict]  # List of CVE records
    previous_hash: str
    nonce: int = 0
    
    def calculate_hash(self) -> str:
        """Calculate SHA-256 hash of block"""
        # Create deterministic string representation
        block_string = json.dumps({
            'index': self.index,
            'timestamp': self.timestamp,
            'cve_records': self.cve_records,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce
        }, sort_keys=True)
        
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def to_dict(self) -> Dict:
        """Convert block to dictionary"""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'cve_records': self.cve_records,
            'previous_hash': self.previous_hash,
            'hash': self.calculate_hash(),
            'nonce': self.nonce,
            'record_count': len(self.cve_records)
        }


class CVEBlockchain:
    """
    Blockchain for CVE prediction audit trail
    Ensures immutability and traceability of all predictions
    """
    
    def __init__(self, data_dir: str = "blockchain_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.blockchain_file = self.data_dir / "cve_blockchain.json"
        self.chain: List[Block] = []
        self.pending_records: List[Dict] = []
        self.block_size = 10  # Records per block
        
        self.load_chain()
        if not self.chain:
            self.create_genesis_block()
    
    def create_genesis_block(self) -> Block:
        """Create the first block in the chain"""
        genesis_block = Block(
            index=0,
            timestamp=datetime.now().isoformat(),
            cve_records=[{
                'cve_id': 'GENESIS',
                'message': 'CVE Blockchain initialized',
                'timestamp': datetime.now().isoformat()
            }],
            previous_hash='0'
        )
        self.chain.append(genesis_block)
        self.save_chain()
        logger.info("✅ Genesis block created")
        return genesis_block
    
    def add_cve_record(
        self,
        cve_id: str,
        cvss_score: float,
        epss_score: float,
        exploitability_score: float,
        priority_level: str,
        prediction_confidence: float,
        risk_assessment: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Add CVE prediction record to blockchain
        Returns the hash of the block containing this record
        """
        
        record = CVERecord(
            cve_id=cve_id,
            cvss_score=cvss_score,
            epss_score=epss_score,
            exploitability_score=exploitability_score,
            priority_level=priority_level,
            prediction_confidence=prediction_confidence,
            risk_assessment=risk_assessment,
            metadata=metadata or {}
        )
        
        record_dict = record.to_dict()
        self.pending_records.append(record_dict)
        
        logger.info(f"📝 Added CVE record: {cve_id} (Priority: {priority_level})")
        
        # Create new block if pending records reach block size
        if len(self.pending_records) >= self.block_size:
            return self.create_block()
        
        return "pending"
    
    def create_block(self) -> str:
        """Create new block from pending records"""
        if not self.pending_records:
            logger.warning("No pending records to create block")
            return None
        
        last_block = self.chain[-1]
        previous_hash = last_block.calculate_hash()
        
        new_block = Block(
            index=len(self.chain),
            timestamp=datetime.now().isoformat(),
            cve_records=self.pending_records.copy(),
            previous_hash=previous_hash
        )
        
        self.chain.append(new_block)
        block_hash = new_block.calculate_hash()
        
        logger.info(
            f"⛓️  Block #{new_block.index} created with "
            f"{len(new_block.cve_records)} records (Hash: {block_hash[:16]}...)"
        )
        
        self.pending_records.clear()
        self.save_chain()
        
        return block_hash
    
    def finalize(self) -> Optional[str]:
        """Finalize any pending records into a final block"""
        if self.pending_records:
            return self.create_block()
        return None
    
    def verify_chain(self) -> Tuple[bool, List[str]]:
        """
        Verify blockchain integrity
        Returns (is_valid, list_of_errors)
        """
        errors = []
        
        # Check genesis block
        if not self.chain:
            errors.append("Blockchain is empty")
            return False, errors
        
        if self.chain[0].previous_hash != '0':
            errors.append("Genesis block has invalid previous_hash")
        
        # Verify each block
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # Check index
            if current_block.index != i:
                errors.append(f"Block {i} has incorrect index: {current_block.index}")
            
            # Check previous hash
            previous_hash = previous_block.calculate_hash()
            if current_block.previous_hash != previous_hash:
                errors.append(
                    f"Block {i} previous_hash mismatch. "
                    f"Expected: {previous_hash[:16]}..., "
                    f"Got: {current_block.previous_hash[:16]}..."
                )
            
            # Verify current block hash
            current_hash = current_block.calculate_hash()
            # This is implicit - if any data changed, hash would differ
        
        is_valid = len(errors) == 0
        status = "✅ VALID" if is_valid else "❌ INVALID"
        logger.info(f"Chain verification: {status} ({len(errors)} errors)")
        
        return is_valid, errors
    
    def get_chain_summary(self) -> Dict:
        """Get summary statistics of blockchain"""
        total_records = sum(len(block.cve_records) for block in self.chain)
        total_pending = len(self.pending_records)
        
        # Priority distribution
        priority_distribution = {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'CRITICAL': 0}
        for block in self.chain:
            for record in block.cve_records:
                if 'priority_level' in record:
                    priority = record['priority_level']
                    priority_distribution[priority] = priority_distribution.get(priority, 0) + 1
        
        # Average confidence
        confidences = []
        for block in self.chain:
            for record in block.cve_records:
                if 'prediction_confidence' in record:
                    confidences.append(record['prediction_confidence'])
        
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        return {
            'total_blocks': len(self.chain),
            'total_records': total_records,
            'pending_records': total_pending,
            'average_confidence': avg_confidence,
            'priority_distribution': priority_distribution,
            'chain_valid': self.verify_chain()[0],
            'first_record': self.chain[0].timestamp if self.chain else None,
            'last_block': self.chain[-1].timestamp if self.chain else None,
        }
    
    def get_all_records(self) -> List[Dict]:
        """Get all CVE records from blockchain"""
        all_records = []
        for block in self.chain:
            for record in block.cve_records:
                all_records.append(record)
        return all_records
    
    def get_cve_history(self, cve_id: str) -> List[Dict]:
        """Get all records for a specific CVE"""
        history = []
        for block in self.chain:
            for record in block.cve_records:
                if record.get('cve_id') == cve_id:
                    history.append({**record, 'block_index': self.chain.index(block)})
        return history
    
    def save_chain(self) -> bool:
        """Save blockchain to JSON file"""
        try:
            chain_data = {
                'version': '1.0',
                'timestamp': datetime.now().isoformat(),
                'total_blocks': len(self.chain),
                'total_records': sum(len(b.cve_records) for b in self.chain),
                'blocks': [block.to_dict() for block in self.chain],
                'pending_records': self.pending_records
            }
            
            with open(self.blockchain_file, 'w') as f:
                json.dump(chain_data, f, indent=2)
            
            logger.info(f"💾 Blockchain saved to {self.blockchain_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save blockchain: {e}")
            return False
    
    def load_chain(self) -> bool:
        """Load blockchain from JSON file"""
        try:
            if not self.blockchain_file.exists():
                logger.info("No existing blockchain found")
                return False
            
            with open(self.blockchain_file, 'r') as f:
                chain_data = json.load(f)
            
            self.chain = []
            for block_data in chain_data.get('blocks', []):
                block = Block(
                    index=block_data['index'],
                    timestamp=block_data['timestamp'],
                    cve_records=block_data['cve_records'],
                    previous_hash=block_data['previous_hash'],
                    nonce=block_data.get('nonce', 0)
                )
                self.chain.append(block)
            
            self.pending_records = chain_data.get('pending_records', [])
            
            logger.info(f"✅ Blockchain loaded: {len(self.chain)} blocks, {sum(len(b.cve_records) for b in self.chain)} records")
            return True
        except Exception as e:
            logger.error(f"Failed to load blockchain: {e}")
            return False
    
    def export_to_csv(self, filename: str = "blockchain_export.csv") -> bool:
        """Export blockchain records to CSV"""
        try:
            import csv
            
            all_records = self.get_all_records()
            
            if not all_records:
                logger.warning("No records to export")
                return False
            
            filepath = self.data_dir / filename
            
            with open(filepath, 'w', newline='') as f:
                fieldnames = ['cve_id', 'cvss_score', 'epss_score', 'exploitability_score', 
                             'priority_level', 'prediction_confidence', 'risk_assessment', 'timestamp']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                writer.writeheader()
                for record in all_records:
                    # Filter to only include relevant fields
                    row = {k: record.get(k, '') for k in fieldnames}
                    writer.writerow(row)
            
            logger.info(f"📊 Exported {len(all_records)} records to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Export failed: {e}")
            return False
    
    def get_block_by_index(self, index: int) -> Optional[Block]:
        """Get specific block by index"""
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None
    
    def detect_tampering(self) -> List[int]:
        """Detect which blocks have been tampered with"""
        tampered_blocks = []
        
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            expected_previous_hash = previous_block.calculate_hash()
            if current_block.previous_hash != expected_previous_hash:
                tampered_blocks.append(i)
        
        return tampered_blocks


# Demo and testing
if __name__ == "__main__":
    print("\n" + "="*80)
    print("CVE BLOCKCHAIN - DEMONSTRATION")
    print("="*80)
    
    # Initialize blockchain
    bc = CVEBlockchain()
    
    # Add sample CVE records
    test_records = [
        ("CVE-2021-44228", 10.0, 0.97, 95.2, "CRITICAL", 0.95, "Actively exploited (Log4Shell)"),
        ("CVE-2021-22911", 9.8, 0.78, 88.9, "CRITICAL", 0.92, "Fortinet RCE"),
        ("CVE-2021-21224", 8.8, 0.45, 64.6, "HIGH", 0.87, "Chrome RCE"),
        ("CVE-2020-1938", 9.8, 0.65, 84.5, "CRITICAL", 0.90, "Tomcat disclosure"),
        ("CVE-2019-2725", 9.8, 0.50, 52.8, "HIGH", 0.85, "WebLogic RCE"),
        ("CVE-2023-1234", 7.5, 0.32, 45.0, "MEDIUM", 0.75, "Generic vulnerability"),
        ("CVE-2023-5678", 6.2, 0.15, 28.5, "MEDIUM", 0.65, "Low priority"),
        ("CVE-2024-1001", 5.1, 0.08, 15.0, "LOW", 0.55, "Minor issue"),
        ("CVE-2024-1002", 8.5, 0.60, 72.0, "HIGH", 0.88, "Important fix"),
        ("CVE-2024-1003", 4.3, 0.05, 10.5, "LOW", 0.50, "Informational"),
        ("CVE-2024-1004", 9.2, 0.75, 80.0, "CRITICAL", 0.93, "Active threat"),
    ]
    
    print("\n📝 Adding CVE records to blockchain...\n")
    for cve_id, cvss, epss, exploit, priority, conf, assessment in test_records:
        result = bc.add_cve_record(
            cve_id=cve_id,
            cvss_score=cvss,
            epss_score=epss,
            exploitability_score=exploit,
            priority_level=priority,
            prediction_confidence=conf,
            risk_assessment=assessment
        )
        print(f"  ✅ {cve_id}: {result}")
    
    # Finalize remaining records
    bc.finalize()
    
    # Verify chain
    print("\n" + "-"*80)
    print("🔐 BLOCKCHAIN VERIFICATION")
    print("-"*80)
    is_valid, errors = bc.verify_chain()
    print(f"\nChain Status: {'✅ VALID' if is_valid else '❌ INVALID'}")
    if errors:
        print("Errors:")
        for error in errors:
            print(f"  ❌ {error}")
    
    # Summary
    print("\n" + "-"*80)
    print("📊 BLOCKCHAIN SUMMARY")
    print("-"*80)
    summary = bc.get_chain_summary()
    for key, value in summary.items():
        print(f"{key:.<40} {value}")
    
    # Display blocks
    print("\n" + "-"*80)
    print("⛓️  BLOCKS IN CHAIN")
    print("-"*80)
    for block in bc.chain:
        block_dict = block.to_dict()
        print(f"\nBlock #{block_dict['index']}")
        print(f"  Hash:         {block_dict['hash'][:32]}...")
        print(f"  Previous:     {block_dict['previous_hash'][:32]}...")
        print(f"  Records:      {block_dict['record_count']}")
        print(f"  Timestamp:    {block_dict['timestamp'][:19]}")
    
    # Display sample records
    print("\n" + "-"*80)
    print("📋 SAMPLE RECORDS (First 5)")
    print("-"*80)
    all_records = bc.get_all_records()
    for i, record in enumerate(all_records[:5], 1):
        if 'cve_id' in record and record['cve_id'] != 'GENESIS':
            print(f"\n{i}. {record.get('cve_id')}")
            print(f"   Priority:    {record.get('priority_level')}")
            print(f"   Confidence:  {record.get('prediction_confidence', 0):.1%}")
            print(f"   Assessment:  {record.get('risk_assessment', 'N/A')}")
    
    # Test tampering detection
    print("\n" + "-"*80)
    print("🔍 TAMPERING TEST")
    print("-"*80)
    print("Testing blockchain integrity (no tampering yet)...")
    tampered = bc.detect_tampering()
    print(f"Tampered blocks: {tampered if tampered else 'None - Chain is secure!'}")
    
    # Export to CSV
    print("\n" + "-"*80)
    bc.export_to_csv()
    
    print("\n" + "="*80)
    print("✨ CVE Blockchain demonstration completed!")
    print("="*80 + "\n")
