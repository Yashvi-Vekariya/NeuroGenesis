# visualize_evolution.py
# Creates beautiful charts showing your agent's evolution

import json
import os
import matplotlib.pyplot as plt
from datetime import datetime

def load_metadata():
    """Load all model metadata files"""
    models_dir = "models"
    metadata = []
    
    for file in os.listdir(models_dir):
        if file.endswith(".meta.json"):
            with open(os.path.join(models_dir, file), 'r') as f:
                data = json.load(f)
                # Extract threshold from filename (model_t45.pt -> 0.45)
                threshold = int(file.split('_t')[1].split('.')[0]) / 100
                data['threshold'] = threshold
                metadata.append(data)
    
    # Sort by timestamp
    metadata.sort(key=lambda x: x['published_at'])
    return metadata

def plot_evolution():
    """Create evolution visualization"""
    metadata = load_metadata()
    
    if not metadata:
        print("❌ No metadata found. Run main.py first!")
        return
    
    # Extract data
    timestamps = [m['published_at'] for m in metadata]
    thresholds = [m['threshold'] for m in metadata]
    
    # Create figure with 2 subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    fig.suptitle('🧠 NeuroGenesis: Self-Evolving Agent Evolution', 
                 fontsize=16, fontweight='bold')
    
    # Plot 1: Threshold Evolution
    ax1.plot(range(len(thresholds)), thresholds, 
             'o-', color='#2E86AB', linewidth=2, markersize=8)
    ax1.axhline(y=0.5, color='red', linestyle='--', 
                label='Optimal (0.5)', alpha=0.7)
    ax1.fill_between(range(len(thresholds)), thresholds, 
                     alpha=0.3, color='#2E86AB')
    ax1.set_ylabel('Threshold Value', fontsize=12, fontweight='bold')
    ax1.set_title('Threshold Adaptation Over Time', fontsize=14)
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    # Plot 2: Update Timeline
    colors = ['green' if m['metadata'].get('applied_by') == 'auto' 
              else 'orange' for m in metadata]
    ax2.scatter(range(len(metadata)), thresholds, 
                c=colors, s=150, alpha=0.7, edgecolors='black')
    ax2.set_xlabel('Evolution Step', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Threshold Value', fontsize=12, fontweight='bold')
    ax2.set_title('Updates: Green=Auto-Accepted, Orange=Human Review', 
                  fontsize=14)
    ax2.grid(True, alpha=0.3)
    
    # Add annotations for key milestones
    if len(thresholds) > 0:
        # First update
        ax1.annotate('First Evolution!', 
                    xy=(0, thresholds[0]), 
                    xytext=(0, thresholds[0] + 0.1),
                    arrowprops=dict(arrowstyle='->', color='red'),
                    fontsize=10, color='red', fontweight='bold')
        
        # Final state
        ax1.annotate('Converged', 
                    xy=(len(thresholds)-1, thresholds[-1]), 
                    xytext=(len(thresholds)-1, thresholds[-1] - 0.1),
                    arrowprops=dict(arrowstyle='->', color='green'),
                    fontsize=10, color='green', fontweight='bold')
    
    plt.tight_layout()
    
    # Save figure
    output_file = 'evolution_chart.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✅ Saved visualization to {output_file}")
    
    # Show plot
    plt.show()

def print_summary():
    """Print text summary of evolution"""
    metadata = load_metadata()
    
    print("\n" + "="*60)
    print("📊 EVOLUTION SUMMARY")
    print("="*60)
    
    if not metadata:
        print("No evolution data found.")
        return
    
    thresholds = [m['threshold'] for m in metadata]
    auto_count = sum(1 for m in metadata if m['metadata'].get('applied_by') == 'auto')
    
    print(f"📈 Total Updates: {len(metadata)}")
    print(f"🤖 Auto-Accepted: {auto_count}")
    print(f"👤 Human Review: {len(metadata) - auto_count}")
    print(f"🎯 Starting Threshold: {thresholds[0]:.3f}")
    print(f"🎯 Final Threshold: {thresholds[-1]:.3f}")
    print(f"📊 Threshold Range: {min(thresholds):.3f} - {max(thresholds):.3f}")
    print(f"✨ Improvement: {((thresholds[-1] - thresholds[0]) / thresholds[0] * 100):.1f}%")
    
    print("\n🔄 Evolution Path:")
    for i, m in enumerate(metadata):
        status = "🤖 AUTO" if m['metadata'].get('applied_by') == 'auto' else "👤 HUMAN"
        print(f"  Step {i+1}: t={m['threshold']:.2f} {status}")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    print("🧠 NeuroGenesis Evolution Visualizer\n")
    
    # Print summary
    print_summary()
    
    # Create visualization
    print("📊 Generating visualization...")
    plot_evolution()
    
    print("\n✅ Analysis complete!")
    print("💡 Tip: Include evolution_chart.png in your README!")