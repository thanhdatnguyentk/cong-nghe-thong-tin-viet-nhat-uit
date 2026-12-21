import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def plot_stress_test():
    csv_file = '../examples/benchmark_results/stress_test_results.csv'
    if not os.path.exists(csv_file):
        print(f"Error: Could not find {csv_file}")
        return

    df = pd.read_csv(csv_file)
    
    # Set seaborn style for better aesthetics
    sns.set_theme(style="whitegrid")
    
    # Get unique operations
    ops = df['Operation'].unique()
    
    for op in ops:
        op_data = df[df['Operation'] == op]
        scale_type = op_data['ScaleType'].iloc[0]
        
        # Create a figure with 2 subplots: 1 for Time (Line), 1 for Speedup (Bar)
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Plot 1: Execution Time
        ax1.plot(op_data['ScaleValue'], op_data['CPU_Time_ms'], marker='o', label='CPU Time', color='red', linewidth=2)
        
        # Only plot GPU if it was recorded properly
        if (op_data['GPU_Time_ms'] > 0).any():
            ax1.plot(op_data['ScaleValue'], op_data['GPU_Time_ms'], marker='s', label='GPU Time', color='green', linewidth=2)
            
        ax1.set_xlabel(scale_type)
        ax1.set_ylabel('Execution Time (ms)')
        ax1.set_title(f'{op}: CPU vs GPU Time')
        ax1.legend()
        ax1.set_yscale('log') # Log scale is often better for exponential growth
        ax1.set_xscale('log') # Since we scale in powers of 2
        
        # Plot 2: Speedup
        if (op_data['Speedup'] > 0).any():
            sns.barplot(data=op_data, x='ScaleValue', y='Speedup', ax=ax2, palette='viridis')
            ax2.set_xlabel(scale_type)
            ax2.set_ylabel('Speedup Factor (CPU / GPU)')
            ax2.set_title(f'{op}: GPU Speedup vs CPU')
            
            # Add a horizontal line at 1.0 (Break-even point)
            ax2.axhline(1.0, color='red', linestyle='--', label='1.0x (Break-even)')
            ax2.legend()
            
            # Add text labels on bars
            for i, p in enumerate(ax2.patches):
                ax2.annotate(f"{p.get_height():.1f}x", 
                             (p.get_x() + p.get_width() / 2., p.get_height()), 
                             ha='center', va='center', 
                             xytext=(0, 9), 
                             textcoords='offset points')
        
        plt.suptitle(f'Stress Test Results: {op}', fontsize=16)
        plt.tight_layout()
        
        output_file = f'stress_test_{op.lower()}.png'
        plt.savefig(output_file, dpi=300)
        print(f"Saved visualization: {output_file}")
        plt.close()

if __name__ == '__main__':
    plot_stress_test()
