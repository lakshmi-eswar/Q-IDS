"""
Generate sample network traffic files for testing Q-IDS.
Creates CSV, JSON, and synthetic PCAP-like data.
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path

def generate_sample_csv(filename='sample_traffic.csv', n_flows=1000):
    """Generate sample CSV traffic file."""
    print(f"Generating {filename} with {n_flows} flows...")
    
    np.random.seed(42)
    
    # Generate features
    data = {
        # Basic flow features
        'duration': np.random.exponential(1.0, n_flows),
        'protocol_type': np.random.choice([6, 17, 1], n_flows),  # TCP, UDP, ICMP
        'src_port': np.random.randint(1024, 65535, n_flows),
        'dst_port': np.random.choice([80, 443, 22, 23, 3389, 8080], n_flows),
        
        # Traffic volume
        'src_bytes': np.random.randint(0, 100000, n_flows),
        'dst_bytes': np.random.randint(0, 100000, n_flows),
        'packets': np.random.randint(1, 1000, n_flows),
        
        # Statistical features
        'wrong_fragment': np.random.randint(0, 5, n_flows),
        'urgent': np.random.randint(0, 3, n_flows),
        'hot': np.random.randint(0, 10, n_flows),
        'num_failed_logins': np.random.randint(0, 5, n_flows),
        'logged_in': np.random.choice([0, 1], n_flows),
        
        # Connection features
        'count': np.random.randint(1, 500, n_flows),
        'srv_count': np.random.randint(1, 500, n_flows),
        'serror_rate': np.random.uniform(0, 1, n_flows),
        'srv_serror_rate': np.random.uniform(0, 1, n_flows),
        'rerror_rate': np.random.uniform(0, 1, n_flows),
        'srv_rerror_rate': np.random.uniform(0, 1, n_flows),
        'same_srv_rate': np.random.uniform(0, 1, n_flows),
        'diff_srv_rate': np.random.uniform(0, 1, n_flows),
    }
    
    # Generate labels (20% attacks)
    labels = np.random.choice(['normal', 'attack'], n_flows, p=[0.8, 0.2])
    
    # Make attacks more distinctive
    attack_indices = np.where(labels == 'attack')[0]
    
    # DDoS attacks: high packet count, short duration
    ddos_indices = attack_indices[:len(attack_indices)//4]
    data['packets'][ddos_indices] = np.random.randint(500, 10000, len(ddos_indices))
    data['duration'][ddos_indices] = np.random.uniform(0.001, 0.1, len(ddos_indices))
    
    # Port scan: many connections, low bytes
    portscan_indices = attack_indices[len(attack_indices)//4:len(attack_indices)//2]
    data['count'][portscan_indices] = np.random.randint(100, 1000, len(portscan_indices))
    data['src_bytes'][portscan_indices] = np.random.randint(0, 100, len(portscan_indices))
    
    # Brute force: failed logins
    bruteforce_indices = attack_indices[len(attack_indices)//2:3*len(attack_indices)//4]
    data['num_failed_logins'][bruteforce_indices] = np.random.randint(3, 10, len(bruteforce_indices))
    
    data['label'] = labels
    
    # Create DataFrame and save
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)
    
    print(f"✅ Created {filename}")
    print(f"   Total flows: {len(df)}")
    print(f"   Normal: {sum(labels == 'normal')}")
    print(f"   Attacks: {sum(labels == 'attack')}")
    
    return filename


def generate_sample_json(filename='sample_traffic.json', n_flows=100):
    """Generate sample JSON traffic file."""
    print(f"\nGenerating {filename} with {n_flows} flows...")
    
    np.random.seed(42)
    
    flows = []
    
    for i in range(n_flows):
        # Determine if attack
        is_attack = np.random.random() < 0.2
        
        if is_attack:
            # Attack flow
            flow = {
                'flow_id': f'flow_{i:05d}',
                'duration': float(np.random.uniform(0.001, 0.5)),
                'protocol': int(np.random.choice([6, 17])),
                'src_port': int(np.random.randint(1024, 65535)),
                'dst_port': int(np.random.choice([80, 443, 22, 23])),
                'packets': int(np.random.randint(100, 10000)),
                'bytes': int(np.random.randint(1000, 100000)),
                'packets_per_second': float(np.random.uniform(100, 10000)),
                'bytes_per_second': float(np.random.uniform(10000, 1000000)),
                'failed_logins': int(np.random.randint(0, 10)),
                'label': 'attack'
            }
        else:
            # Normal flow
            flow = {
                'flow_id': f'flow_{i:05d}',
                'duration': float(np.random.uniform(0.1, 10.0)),
                'protocol': int(np.random.choice([6, 17, 1])),
                'src_port': int(np.random.randint(1024, 65535)),
                'dst_port': int(np.random.choice([80, 443, 8080])),
                'packets': int(np.random.randint(1, 100)),
                'bytes': int(np.random.randint(100, 10000)),
                'packets_per_second': float(np.random.uniform(1, 100)),
                'bytes_per_second': float(np.random.uniform(100, 10000)),
                'failed_logins': 0,
                'label': 'normal'
            }
        
        flows.append(flow)
    
    # Save as JSON
    data = {'flows': flows}
    
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"✅ Created {filename}")
    print(f"   Total flows: {len(flows)}")
    print(f"   Normal: {sum(1 for f in flows if f['label'] == 'normal')}")
    print(f"   Attacks: {sum(1 for f in flows if f['label'] == 'attack')}")
    
    return filename


def generate_all_samples():
    """Generate all sample files."""
    print("=" * 70)
    print("Sample Network Traffic File Generator")
    print("=" * 70)
    
    # Create data directory
    data_dir = Path('data')
    data_dir.mkdir(exist_ok=True)
    
    # Generate files
    csv_file = generate_sample_csv(str(data_dir / 'sample_traffic.csv'), n_flows=1000)
    json_file = generate_sample_json(str(data_dir / 'sample_traffic.json'), n_flows=100)
    
    print("\n" + "=" * 70)
    print("Sample Files Created Successfully!")
    print("=" * 70)
    print(f"\nCSV File:  {csv_file}")
    print(f"JSON File: {json_file}")
    
    print("\nTo detect threats, run:")
    print(f"  python detect_from_file.py {csv_file}")
    print(f"  python detect_from_file.py {json_file}")
    
    return csv_file, json_file


if __name__ == "__main__":
    generate_all_samples()
