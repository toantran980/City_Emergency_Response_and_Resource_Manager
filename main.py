import os
import sys
from colorama import init, Fore, Style
from models import CityMap, Incident, Resource
from data_generator import create_sample_city, create_sample_incidents, create_sample_resources
from algorithms.routing import dijkstra
from algorithms.mst import kruskal
from algorithms.scheduling import activity_selection, knapsack_scheduling
from algorithms.searching import kmp_search
from algorithms.sorting import merge_sort_incidents
from algorithms.compression import huffman_encoding
from visualizer import plot_city_map

init(autoreset=True)

def print_header(title):
    print(Fore.CYAN + Style.BRIGHT + "\n" + "="*70)
    print(Fore.CYAN + Style.BRIGHT + f" {title}".center(70))
    print(Fore.CYAN + Style.BRIGHT + "="*70)

def main():
    city = create_sample_city()
    incidents = create_sample_incidents()
    resources = create_sample_resources()
    
    while True:
        print_header("City Emergency Response Dashboard")
        print("1. View City Map & Route Emergency Vehicle (Dijkstra)")
        print("2. Infrastructure Planning / Coverage Zone (MST)")
        print("3. Incident Scheduling & Allocation (Activity Selection / Knapsack)")
        print("4. Search Incident Logs (KMP)")
        print("5. Sorted Incident Report (Merge Sort)")
        print("6. Compress Logs (Huffman Coding)")
        print("7. Exit")
        
        choice = input("\nSelect an option (1-7): ")
        
        if choice == '1':
            print_header("Shortest Path Routing")
            print("Available Zones:", ", ".join(city.nodes))
            start = input("Enter start zone (e.g., Downtown): ")
            end = input("Enter destination zone (e.g., Airport): ")
            
            if start in city.nodes and end in city.nodes:
                path, cost = dijkstra(city, start, end)
                if path:
                    print(Fore.GREEN + f"Optimal Route: {' -> '.join(path)}")
                    print(Fore.GREEN + f"Estimated Travel Time: {cost} mins")
                    try:
                        plot_city_map(city, highlight_path=path)
                        print(Fore.YELLOW + "Map visualization opened in a new window. Close it to continue.")
                    except Exception as e:
                        print(Fore.RED + f"Visualization error: {e}")
                else:
                    print(Fore.RED + "No path found.")
            else:
                print(Fore.RED + "Invalid zones entered.")
                
        elif choice == '2':
            print_header("Emergency Coverage Network (MST)")
            mst, total_cost = kruskal(city)
            print(Fore.GREEN + "Minimum Spanning Tree Edges:")
            for u, v, w in mst:
                print(f" - {u} <-> {v} (Cost: {w})")
            print(Fore.GREEN + f"Total Infrastructure Cost: {total_cost}")
            try:
                plot_city_map(city, mst_edges=mst)
                print(Fore.YELLOW + "Map visualization opened in a new window. Close it to continue.")
            except Exception as e:
                print(Fore.RED + f"Visualization error: {e}")
                
        elif choice == '3':
            print_header("Incident Scheduling")
            print("1. Maximize non-overlapping incidents a single responder can handle (Activity Selection)")
            print("2. Maximize priority value for a shift (0/1 Knapsack)")
            sub_choice = input("Select method (1/2): ")
            
            if sub_choice == '1':
                selected = activity_selection(incidents)
                print(Fore.GREEN + f"Maximum non-overlapping incidents ({len(selected)}):")
                for inc in selected:
                    print(f" - {inc.id}: Time {inc.start_time} to {inc.end_time} ({inc.type} in {inc.zone})")
            elif sub_choice == '2':
                try:
                    hours = int(input("Enter maximum shift hours available (e.g., 8): "))
                    selected, val = knapsack_scheduling(incidents, hours)
                    print(Fore.GREEN + f"Selected incidents for max priority (Total Priority: {val}):")
                    for inc in selected:
                        print(f" - {inc.id}: {inc.duration} hrs, Prio {inc.priority} ({inc.type})")
                except ValueError:
                    print(Fore.RED + "Invalid hours.")
            else:
                print(Fore.RED + "Invalid choice.")
                
        elif choice == '4':
            print_header("Log Search (KMP Algorithm)")
            keyword = input("Enter keyword to search (e.g., 'fire', 'injury', 'chemical'): ")
            found_count = 0
            for inc in incidents:
                matches = kmp_search(keyword, inc.description)
                if matches:
                    found_count += 1
                    print(Fore.YELLOW + f"Match found in {inc.id} ({inc.type}):")
                    # Highlight keyword
                    desc = inc.description
                    # We need to process matches from right to left to avoid index shifting
                    # However, my KMP is case-insensitive, but matches indices.
                    # Since KMP returns start indices, let's inject color codes.
                    parts = []
                    last_idx = 0
                    for match_idx in matches:
                        parts.append(desc[last_idx:match_idx])
                        parts.append(Fore.RED + desc[match_idx:match_idx+len(keyword)] + Fore.YELLOW)
                        last_idx = match_idx + len(keyword)
                    parts.append(desc[last_idx:])
                    colored_desc = "".join(parts)
                    print(f"  {colored_desc}")
            if found_count == 0:
                print("No matches found.")
                
        elif choice == '5':
            print_header("Prioritized Incident Dashboard (Merge Sort)")
            sorted_incs = merge_sort_incidents(incidents, key='priority', reverse=True)
            print(f"{'ID':<8} | {'Priority':<8} | {'Type':<10} | {'Zone':<15} | {'Description'}")
            print("-" * 75)
            for inc in sorted_incs:
                color = Fore.RED if inc.priority >= 4 else (Fore.YELLOW if inc.priority == 3 else Fore.WHITE)
                print(color + f"{inc.id:<8} | {inc.priority:<8} | {inc.type:<10} | {inc.zone:<15} | {inc.description}")
                
        elif choice == '6':
            print_header("Log Compression (Huffman Coding)")
            full_log = "\n".join([f"{inc.id}: {inc.description}" for inc in incidents])
            print("Original Log Sample:")
            print(full_log[:100] + "...\n")
            
            encoded, codes = huffman_encoding(full_log)
            if encoded:
                orig_size = len(full_log) * 8 # assuming 8-bit ASCII
                comp_size = len(encoded)
                print(Fore.GREEN + f"Original Size: {orig_size} bits")
                print(Fore.GREEN + f"Compressed Size: {comp_size} bits")
                print(Fore.GREEN + f"Compression Ratio: {comp_size / orig_size:.2%}")
                print("\nHuffman Codes Sample:")
                for k, v in list(codes.items())[:5]:
                    key_repr = repr(k) if k == '\n' else f"'{k}'"
                    print(f" {key_repr}: {v}")
                    
        elif choice == '7':
            print("Exiting...")
            break
        else:
            print(Fore.RED + "Invalid option. Please try again.")

if __name__ == "__main__":
    main()
