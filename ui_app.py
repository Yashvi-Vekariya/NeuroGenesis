# ui_app_integrated.py
# Fully integrated Streamlit UI with agent execution and chart generation

import streamlit as st
import json
import os
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import subprocess
import sys
import time

# Page config
st.set_page_config(
    page_title="NeuroGenesis - Self-Evolving Agent",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .big-font {
        font-size:30px !important;
        font-weight: bold;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)

# Directories
PENDING_DIR = "registry/pending"
APPROVED_DIR = "registry/approved"
REJECTED_DIR = "registry/rejected"
MODELS_DIR = "models"

for directory in [PENDING_DIR, APPROVED_DIR, REJECTED_DIR]:
    os.makedirs(directory, exist_ok=True)

# Session state for agent running status
if 'agent_running' not in st.session_state:
    st.session_state.agent_running = False
if 'agent_output' not in st.session_state:
    st.session_state.agent_output = []

# Functions
def load_model_metadata():
    """Load all model metadata"""
    metadata = []
    if not os.path.exists(MODELS_DIR):
        return []
    
    for file in os.listdir(MODELS_DIR):
        if file.endswith(".meta.json"):
            try:
                with open(os.path.join(MODELS_DIR, file), 'r') as f:
                    data = json.load(f)
                    threshold = int(file.split('_t')[1].split('.')[0]) / 100
                    data['threshold'] = threshold
                    data['model_name'] = file.replace('.meta.json', '')
                    metadata.append(data)
            except:
                continue
    
    metadata.sort(key=lambda x: x['published_at'])
    return metadata

def run_agent_background():
    """Run main.py in background"""
    try:
        # Run main.py
        process = subprocess.Popen(
            [sys.executable, "main.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        
        output_lines = []
        
        # Read output in real-time
        for line in iter(process.stdout.readline, ''):
            if line:
                output_lines.append(line.strip())
                yield line.strip()
        
        process.wait()
        
        if process.returncode == 0:
            yield "✅ Agent evolution complete!"
        else:
            yield f"❌ Error: {process.stderr.read()}"
            
    except Exception as e:
        yield f"❌ Error running agent: {str(e)}"

def generate_charts():
    """Generate evolution charts using matplotlib"""
    try:
        import matplotlib
        matplotlib.use('Agg')  # Non-interactive backend
        import matplotlib.pyplot as plt
        
        metadata = load_model_metadata()
        
        if not metadata:
            return None
        
        thresholds = [m['threshold'] for m in metadata]
        
        # Create figure
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        fig.suptitle('🧠 NeuroGenesis: Agent Evolution', fontsize=16, fontweight='bold')
        
        # Plot 1: Threshold Evolution
        ax1.plot(range(len(thresholds)), thresholds, 
                'o-', color='#2E86AB', linewidth=2, markersize=8)
        ax1.axhline(y=0.5, color='red', linestyle='--', label='Target (0.5)', alpha=0.7)
        ax1.fill_between(range(len(thresholds)), thresholds, alpha=0.3, color='#2E86AB')
        ax1.set_ylabel('Threshold Value', fontsize=12, fontweight='bold')
        ax1.set_title('Threshold Adaptation Over Time', fontsize=14)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.set_ylim(0, 1)
        
        # Plot 2: Update Timeline
        colors = ['#2ECC71' if m['metadata'].get('applied_by') == 'auto' 
                  else '#E67E22' for m in metadata]
        ax2.scatter(range(len(metadata)), thresholds, 
                    c=colors, s=200, alpha=0.7, edgecolors='black', linewidths=2)
        ax2.set_xlabel('Evolution Step', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Threshold Value', fontsize=12, fontweight='bold')
        ax2.set_title('Green=Auto-Accepted, Orange=Human Review', fontsize=14)
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(0, 1)
        
        plt.tight_layout()
        
        # Save
        output_file = 'evolution_chart.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
        
        return output_file
        
    except Exception as e:
        st.error(f"Error generating charts: {str(e)}")
        return None

def plot_evolution_interactive():
    """Create interactive evolution chart with Plotly"""
    metadata = load_model_metadata()
    
    if not metadata:
        return None
    
    thresholds = [m['threshold'] for m in metadata]
    steps = list(range(len(thresholds)))
    colors = ['#2ECC71' if m['metadata'].get('applied_by') == 'auto' 
              else '#E67E22' for m in metadata]
    
    fig = go.Figure()
    
    # Add threshold line
    fig.add_trace(go.Scatter(
        x=steps, y=thresholds,
        mode='lines+markers',
        name='Threshold',
        line=dict(color='#2E86AB', width=3),
        marker=dict(size=12, color=colors, 
                   line=dict(color='white', width=2)),
        hovertemplate='Step %{x}<br>Threshold: %{y:.2f}<extra></extra>'
    ))
    
    # Add target line
    fig.add_hline(y=0.5, line_dash="dash", line_color="red",
                  annotation_text="Target (0.5)")
    
    fig.update_layout(
        title="🧠 Agent Evolution: Threshold Adaptation",
        xaxis_title="Evolution Step",
        yaxis_title="Threshold Value",
        hovermode='x unified',
        height=400,
        template="plotly_white"
    )
    
    return fig

# Main App
def main():
    # Header
    st.markdown('<p class="big-font">🧠 NeuroGenesis Control Center</p>', 
                unsafe_allow_html=True)
    st.markdown("**Self-Evolving AI Agent Dashboard**")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("📊 System Status")
        
        # Stats
        pending_count = len([f for f in os.listdir(PENDING_DIR) if f.endswith('.json')])
        approved_count = len([f for f in os.listdir(APPROVED_DIR) if f.endswith('.json')])
        rejected_count = len([f for f in os.listdir(REJECTED_DIR) if f.endswith('.json')])
        metadata = load_model_metadata()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("⏳ Pending", pending_count)
            st.metric("✅ Approved", approved_count)
        with col2:
            st.metric("❌ Rejected", rejected_count)
            st.metric("🤖 Models", len(metadata))
        
        st.markdown("---")
        
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 🎯 Quick Actions")
        
        # Run Agent Button
        if st.button("▶️ Run Agent", use_container_width=True, type="primary", 
                    disabled=st.session_state.agent_running):
            st.session_state.agent_running = True
            
            with st.spinner("🚀 Running agent..."):
                output_container = st.empty()
                
                for line in run_agent_background():
                    st.session_state.agent_output.append(line)
                    output_container.text_area(
                        "Agent Output:", 
                        value="\n".join(st.session_state.agent_output[-20:]),
                        height=300
                    )
                
                st.session_state.agent_running = False
                st.success("✅ Agent completed!")
                st.balloons()
                time.sleep(2)
                st.rerun()
        
        # Generate Charts Button
        if st.button("📊 Generate Charts", use_container_width=True):
            with st.spinner("📊 Generating charts..."):
                chart_file = generate_charts()
                
                if chart_file and os.path.exists(chart_file):
                    st.success(f"✅ Chart saved: {chart_file}")
                    st.image(chart_file, caption="Evolution Chart")
                else:
                    st.error("❌ No data to visualize. Run agent first!")
        
        # Show agent status
        if st.session_state.agent_running:
            st.warning("⚙️ Agent is running...")
    
    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Dashboard", 
        "📋 Review Proposals", 
        "🤖 Models", 
        "📚 History"
    ])
    
    # Tab 1: Dashboard
    with tab1:
        st.header("Evolution Dashboard")
        
        metadata = load_model_metadata()
        
        if metadata:
            # Metrics row
            col1, col2, col3, col4 = st.columns(4)
            
            thresholds = [m['threshold'] for m in metadata]
            
            with col1:
                st.metric("Total Evolutions", len(metadata))
            with col2:
                improvement = ((thresholds[-1] - thresholds[0]) / thresholds[0]) * 100
                st.metric("Improvement", f"{improvement:.1f}%", 
                         delta=f"+{thresholds[-1] - thresholds[0]:.2f}")
            with col3:
                st.metric("Current Threshold", f"{thresholds[-1]:.2f}")
            with col4:
                auto_count = sum(1 for m in metadata if m['metadata'].get('applied_by') == 'auto')
                st.metric("Auto-Accepted", f"{auto_count}/{len(metadata)}")
            
            st.markdown("---")
            
            # Evolution chart
            fig = plot_evolution_interactive()
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            
            # Evolution timeline
            st.subheader("🔄 Evolution Timeline")
            
            timeline_data = []
            for i, m in enumerate(metadata):
                timeline_data.append({
                    "Step": i + 1,
                    "Model": m['model_name'],
                    "Threshold": f"{m['threshold']:.2f}",
                    "Applied By": m['metadata'].get('applied_by', 'unknown').upper(),
                    "Timestamp": datetime.fromtimestamp(m['published_at']).strftime('%Y-%m-%d %H:%M:%S')
                })
            
            df = pd.DataFrame(timeline_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Download chart button
            if os.path.exists('evolution_chart.png'):
                with open('evolution_chart.png', 'rb') as f:
                    st.download_button(
                        label="📥 Download Evolution Chart",
                        data=f,
                        file_name="evolution_chart.png",
                        mime="image/png"
                    )
            
        else:
            st.info("🚀 No evolution data yet. Click '▶️ Run Agent' in the sidebar!")
            st.markdown("### How it works:")
            st.markdown("""
            1. Click **▶️ Run Agent** to start evolution
            2. Agent will run 40 iterations
            3. Watch it improve from ~20% to ~95% success rate
            4. All models are saved with metadata
            5. Click **📊 Generate Charts** to visualize
            """)
    
    # Tab 2: Review Proposals  
    with tab2:
        st.header("📋 Pending Proposals")
        
        pending_files = [f for f in os.listdir(PENDING_DIR) if f.endswith('.json')]
        
        if not pending_files:
            st.success("✅ No pending proposals — All clear!")
        else:
            st.warning(f"⚠️ {len(pending_files)} proposal(s) awaiting review")
            
            for idx, prop_file in enumerate(pending_files):
                prop_path = os.path.join(PENDING_DIR, prop_file)
                
                with open(prop_path, 'r') as f:
                    proposal = json.load(f)
                
                with st.expander(f"📝 Proposal {idx + 1}: {prop_file}", expanded=True):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.json(proposal)
                    
                    with col2:
                        st.markdown("### Actions")
                        
                        if st.button("✅ Approve", key=f"approve_{prop_file}", 
                                   type="primary", use_container_width=True):
                            approved_path = os.path.join(APPROVED_DIR, prop_file)
                            os.rename(prop_path, approved_path)
                            st.success("✅ Approved!")
                            st.balloons()
                            st.rerun()
                        
                        if st.button("❌ Reject", key=f"reject_{prop_file}", 
                                   use_container_width=True):
                            rejected_path = os.path.join(REJECTED_DIR, prop_file)
                            os.rename(prop_path, rejected_path)
                            st.warning("❌ Rejected")
                            st.rerun()
    
    # Tab 3: Models
    with tab3:
        st.header("🤖 Saved Models")
        
        metadata = load_model_metadata()
        
        if metadata:
            st.success(f"Found {len(metadata)} models")
            
            for m in reversed(metadata):
                with st.expander(f"📦 {m['model_name']} (Threshold: {m['threshold']:.2f})"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**Model Info:**")
                        st.write(f"• Threshold: `{m['threshold']:.2f}`")
                        st.write(f"• Applied By: `{m['metadata'].get('applied_by', 'unknown')}`")
                        st.write(f"• Checksum: `{m['checksum'][:32]}...`")
                    
                    with col2:
                        st.markdown("**Timestamp:**")
                        timestamp = datetime.fromtimestamp(m['published_at'])
                        st.write(timestamp.strftime('%Y-%m-%d %H:%M:%S'))
        else:
            st.info("No models saved yet. Run the agent first!")
    
    # Tab 4: History
    with tab4:
        st.header("📚 Decision History")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("✅ Approved Proposals")
            approved_files = [f for f in os.listdir(APPROVED_DIR) if f.endswith('.json')]
            
            if approved_files:
                for f in approved_files:
                    st.success(f"✓ {f}")
            else:
                st.info("No approved proposals yet")
        
        with col2:
            st.subheader("❌ Rejected Proposals")
            rejected_files = [f for f in os.listdir(REJECTED_DIR) if f.endswith('.json')]
            
            if rejected_files:
                for f in rejected_files:
                    st.error(f"✗ {f}")
            else:
                st.info("No rejected proposals yet")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center'>
        <p>🧠 <b>NeuroGenesis</b> — Self-Evolving AI Agent</p>
        <p style='font-size: 12px; color: gray;'>
            Meta-Learning • AI Safety • Autonomous Improvement
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()