import networkx as nx
import matplotlib.pyplot as plt

def plot_city_map(city_map, highlight_path=None, mst_edges=None):
    # Set a premium dark theme
    plt.style.use('dark_background')
    
    G = nx.Graph()
    for u in city_map.graph:
        for v, weight in city_map.graph[u].items():
            G.add_edge(u, v, weight=weight)
            
    pos = nx.spring_layout(G, seed=42) # Consistent layout
    
    # Check if we're in Streamlit to avoid duplicating the figure creation if it's already created
    if not hasattr(plt, 'is_streamlit'):
        fig = plt.figure(figsize=(10, 8))
        fig.patch.set_facecolor('#16213e')
        ax = plt.gca()
        ax.set_facecolor('#16213e')
    else:
        ax = plt.gca()
        ax.set_facecolor('none') # Transparent for streamlit
        
    # Draw base graph nodes with a neon aesthetic
    nx.draw_networkx_nodes(G, pos, node_size=800, node_color='#1a1a2e', edgecolors='#00f3ff', linewidths=2)
    nx.draw_networkx_labels(G, pos, font_size=8, font_family='sans-serif', font_weight='bold', font_color='white')
    
    # Edges
    if mst_edges:
        mst_ebunch = [(u, v) for u, v, w in mst_edges]
        mst_ebunch_full = set(mst_ebunch + [(v, u) for u, v in mst_ebunch])
        
        non_mst = [e for e in G.edges if e not in mst_ebunch_full]
        nx.draw_networkx_edges(G, pos, edgelist=non_mst, edge_color='#4f5b66', style='dashed', alpha=0.4, width=1.5)
        
        valid_mst = [e for e in G.edges if e in mst_ebunch_full]
        # Neon green for MST
        nx.draw_networkx_edges(G, pos, edgelist=valid_mst, edge_color='#00ff9d', width=4, alpha=0.9)
        
    elif highlight_path:
        path_edges = list(zip(highlight_path, highlight_path[1:]))
        path_edges_full = set(path_edges + [(v, u) for u, v in path_edges])
        
        non_path = [e for e in G.edges if e not in path_edges_full]
        nx.draw_networkx_edges(G, pos, edgelist=non_path, edge_color='#4f5b66', alpha=0.4, width=1.5)
        
        valid_path = [e for e in G.edges if e in path_edges_full]
        # Neon pink/red for Routing Path
        nx.draw_networkx_edges(G, pos, edgelist=valid_path, edge_color='#ff416c', width=5, alpha=0.9)
        
    else:
        nx.draw_networkx_edges(G, pos, edge_color='#4f5b66', alpha=0.6, width=2)
        
    # Edge labels (Weights) - clean and glowing text
    edge_labels = nx.get_edge_attributes(G, 'weight')
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels, 
        font_color='#00f3ff', font_weight='bold', font_size=8,
        bbox=dict(facecolor='#1a1a2e', edgecolor='none', alpha=0.7, pad=1)
    )
    
    if not hasattr(plt, 'is_streamlit'):
        plt.title("City Emergency Response Map", color='white', pad=20, fontsize=16, fontweight='bold')
    
    plt.axis('off')
    
    if not hasattr(plt, 'is_streamlit'):
        plt.show(block=False)
