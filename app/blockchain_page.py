"""
Blockchain Audit Trail Visualization Page
Displays immutable CVE prediction records with integrity verification
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.blockchain import CVEBlockchain

def initialize_blockchain():
    """Initialize blockchain instance"""
    if 'blockchain' not in st.session_state:
        st.session_state.blockchain = CVEBlockchain()
    return st.session_state.blockchain

def render_blockchain_page():
    """Main blockchain visualization page"""
    
    st.title("⛓️ CVE Blockchain - Audit Trail")
    st.markdown("""
    Immutable audit trail of all CVE predictions and risk assessments.
    Every prediction is cryptographically secured in an unbreakable blockchain.
    """)
    
    bc = initialize_blockchain()
    
    # Create tabs for different views
    tabs = st.tabs(["📊 Statistics", "🔗 Chain Browser", "✅ Verification", "📥 Export"])
    
    with tabs[0]:
        render_statistics_tab(bc)
    
    with tabs[1]:
        render_chain_browser_tab(bc)
    
    with tabs[2]:
        render_verification_tab(bc)
    
    with tabs[3]:
        render_export_tab(bc)


def render_statistics_tab(bc: CVEBlockchain):
    """Statistics and summary view"""
    st.subheader("📊 Blockchain Statistics")
    
    summary = bc.get_chain_summary()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Blocks",
            value=summary['total_blocks'],
            delta="records stored"
        )
    
    with col2:
        st.metric(
            label="Total Records",
            value=summary['total_records'],
            delta="CVE predictions"
        )
    
    with col3:
        st.metric(
            label="Avg Confidence",
            value=f"{summary['average_confidence']:.1%}",
            delta="prediction quality"
        )
    
    with col4:
        status = "✅ SECURE" if summary['chain_valid'] else "⚠️ TAMPERED"
        st.metric(
            label="Chain Status",
            value=status
        )
    
    st.divider()
    
    # Priority distribution
    st.subheader("🎯 Priority Distribution")
    
    priority_data = summary['priority_distribution']
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Create pie chart
        df_priority = pd.DataFrame({
            'Priority': list(priority_data.keys()),
            'Count': list(priority_data.values())
        })
        
        # Define colors for priorities
        colors = {
            'CRITICAL': '#FF4444',
            'HIGH': '#FF9500',
            'MEDIUM': '#FFD700',
            'LOW': '#44AA44'
        }
        color_list = [colors.get(p, '#888888') for p in df_priority['Priority']]
        
        fig = px.pie(
            df_priority,
            values='Count',
            names='Priority',
            title='CVE Risk Distribution',
            color='Priority',
            color_discrete_map=colors,
            hole=0.3
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Statistics
        st.write("**Priority Breakdown:**")
        for priority, count in sorted(priority_data.items(), key=lambda x: ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].index(x[0])):
            percentage = (count / summary['total_records'] * 100) if summary['total_records'] > 0 else 0
            st.write(f"- **{priority}**: {count} records ({percentage:.1f}%)")
    
    st.divider()
    
    # Timeline
    st.subheader("📅 Timeline")
    if summary['first_record']:
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**First Record:** {summary['first_record'][:19]}")
        with col2:
            st.info(f"**Last Block:** {summary['last_block'][:19]}")
    
    # Pending records
    if len(bc.pending_records) > 0:
        st.warning(f"⏳ **Pending Records:** {len(bc.pending_records)} record(s) waiting to be finalized into a block")


def render_chain_browser_tab(bc: CVEBlockchain):
    """Browse blockchain blocks and records"""
    st.subheader("🔗 Blockchain Browser")
    
    if not bc.chain:
        st.error("No blocks in blockchain")
        return
    
    # Block selector
    block_options = {f"Block #{b.index} ({len(b.cve_records)} records)": b.index 
                     for b in bc.chain}
    selected_block_name = st.selectbox("Select Block", list(block_options.keys()))
    selected_block_index = block_options[selected_block_name]
    
    block = bc.chain[selected_block_index]
    block_dict = block.to_dict()
    
    # Block details
    st.subheader(f"Block #{block_dict['index']}")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write(f"**Timestamp:** {block_dict['timestamp'][:19]}")
    with col2:
        st.write(f"**Records:** {block_dict['record_count']}")
    with col3:
        st.write(f"**Nonce:** {block_dict['nonce']}")
    
    st.divider()
    
    # Hash information
    st.subheader("🔐 Cryptographic Hashing")
    
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Previous Hash:**")
        st.code(block_dict['previous_hash'][:64], language="text")
    with col2:
        st.write("**Block Hash:**")
        st.code(block_dict['hash'][:64], language="text")
    
    st.caption("Any change to block data will completely change its hash, making tampering immediately detectable.")
    
    st.divider()
    
    # Records in block
    st.subheader(f"📋 Records in Block #{block_dict['index']}")
    
    if block_dict['record_count'] > 0:
        # Create dataframe from records
        records_list = []
        for record in block.cve_records:
            records_list.append({
                'CVE ID': record.get('cve_id', 'N/A'),
                'Priority': record.get('priority_level', 'N/A'),
                'CVSS': f"{record.get('cvss_score', 0):.1f}",
                'Exploitability': f"{record.get('exploitability_score', 0):.1f}%",
                'Confidence': f"{record.get('prediction_confidence', 0):.1%}",
                'Assessment': record.get('risk_assessment', '')[:50]
            })
        
        df = pd.DataFrame(records_list)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No records in this block")
    
    # Full JSON view
    with st.expander("📝 Full Block JSON"):
        st.json(block_dict)


def render_verification_tab(bc: CVEBlockchain):
    """Blockchain verification and integrity checking"""
    st.subheader("✅ Blockchain Verification")
    
    st.write("Click the button below to verify the entire blockchain for tampering or corruption.")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("🔍 Verify Blockchain Integrity", use_container_width=True):
            with st.spinner("Verifying blockchain..."):
                is_valid, errors = bc.verify_chain()
            
            if is_valid:
                st.success("✅ **BLOCKCHAIN IS VALID AND SECURE**")
                st.write("All blocks verified. No tampering detected.")
            else:
                st.error("⚠️ **TAMPERING DETECTED!**")
                st.write(f"Found {len(errors)} integrity issues:")
                for error in errors:
                    st.warning(f"❌ {error}")
    
    with col2:
        if st.button("🚨 Detect Tampering", use_container_width=True):
            with st.spinner("Scanning..."):
                tampered_blocks = bc.detect_tampering()
            
            if not tampered_blocks:
                st.success("✅ No tampering detected")
            else:
                st.error(f"⚠️ Found tampering in {len(tampered_blocks)} block(s): {tampered_blocks}")
    
    st.divider()
    
    # Verification explanation
    st.info("""
    **How Blockchain Verification Works:**
    
    1. **Hash Chain:** Each block contains the hash of the previous block
    2. **Tamper Detection:** If ANY data is modified, its hash changes completely
    3. **Chain Break:** A modified block breaks the connection to all subsequent blocks
    4. **Immutability:** The only way to tamper without detection is to recalculate ALL subsequent hashes
    
    This makes blockchain an excellent audit trail for compliance and forensics.
    """)
    
    # Chain visualization
    st.subheader("⛓️ Chain Structure")
    
    chain_data = []
    for i, block in enumerate(bc.chain):
        block_dict = block.to_dict()
        chain_data.append({
            'Block': f"#{i}",
            'Records': block_dict['record_count'],
            'Hash': block_dict['hash'][:16] + "...",
            'Timestamp': block_dict['timestamp'][:10]
        })
    
    df_chain = pd.DataFrame(chain_data)
    st.dataframe(df_chain, use_container_width=True)
    
    # Statistics
    st.subheader("📊 Verification Statistics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Blocks", len(bc.chain))
    
    with col2:
        st.metric("Total Records", sum(len(b.cve_records) for b in bc.chain))
    
    with col3:
        is_valid, _ = bc.verify_chain()
        status = "✅ SECURE" if is_valid else "❌ COMPROMISED"
        st.metric("Status", status)


def render_export_tab(bc: CVEBlockchain):
    """Export blockchain data"""
    st.subheader("📥 Export Audit Trail")
    
    st.write("Export the blockchain audit trail for compliance, forensics, or backup.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # CSV Export
        st.subheader("CSV Export")
        if st.button("📊 Export as CSV", use_container_width=True):
            if bc.export_to_csv("blockchain_audit.csv"):
                # Read the file
                csv_file = Path("blockchain_data/blockchain_audit.csv")
                if csv_file.exists():
                    with open(csv_file, 'r') as f:
                        csv_data = f.read()
                    
                    st.download_button(
                        label="⬇️ Download CSV",
                        data=csv_data,
                        file_name="blockchain_audit.csv",
                        mime="text/csv"
                    )
                    st.success("✅ CSV export ready")
            else:
                st.error("Failed to export CSV")
    
    with col2:
        # JSON Export
        st.subheader("JSON Export")
        if st.button("🔗 Export as JSON", use_container_width=True):
            try:
                # Create full blockchain JSON
                import json
                blockchain_json = {
                    'version': '1.0',
                    'total_blocks': len(bc.chain),
                    'total_records': sum(len(b.cve_records) for b in bc.chain),
                    'blocks': [b.to_dict() for b in bc.chain]
                }
                
                json_str = json.dumps(blockchain_json, indent=2)
                
                st.download_button(
                    label="⬇️ Download JSON",
                    data=json_str,
                    file_name="blockchain_audit.json",
                    mime="application/json"
                )
                st.success("✅ JSON export ready")
            except Exception as e:
                st.error(f"Failed to export JSON: {e}")
    
    st.divider()
    
    # Data preview
    st.subheader("📋 Data Preview")
    
    all_records = bc.get_all_records()
    
    if all_records:
        # Filter out genesis block
        filtered_records = [r for r in all_records if r.get('cve_id') != 'GENESIS']
        
        if filtered_records:
            df_records = pd.DataFrame(filtered_records)
            
            # Select columns to display
            display_cols = ['cve_id', 'priority_level', 'cvss_score', 'epss_score', 
                          'exploitability_score', 'prediction_confidence', 'timestamp']
            
            available_cols = [c for c in display_cols if c in df_records.columns]
            
            st.dataframe(
                df_records[available_cols],
                use_container_width=True,
                height=400
            )
            
            st.caption(f"Showing {len(filtered_records)} CVE records from blockchain")
        else:
            st.info("No CVE records in blockchain yet")
    else:
        st.info("Blockchain is empty")


if __name__ == "__main__":
    render_blockchain_page()
