import json
import glob
from pathlib import Path

species_meta = {
    "Acipenser baerii": {"family": "Acipenseridae", "habitat": "Freshwater"},
    "Acipenser brevirostrum": {"family": "Acipenseridae", "habitat": "Freshwater"},
    "Acipenser gueldenstaedtii": {"family": "Acipenseridae", "habitat": "Freshwater"},
    "Acipenser persicus": {"family": "Acipenseridae", "habitat": "Marine"},
    "Acipenser ruthenus": {"family": "Acipenseridae", "habitat": "Freshwater"},
    "Anguilla anguilla": {"family": "Anguillidae", "habitat": "Diadromous"},
    "Anguilla japonica": {"family": "Anguillidae", "habitat": "Diadromous"},
    "Anguillidae": {"family": "Anguillidae", "habitat": "Diadromous"},
    "Chalcalburnus chalcoides": {"family": "Cyprinidae", "habitat": "Freshwater"},
    "Clarias gariepinus": {"family": "Clariidae", "habitat": "Freshwater"},
    "Colossoma macropomum": {"family": "Serrasalmidae", "habitat": "Freshwater"},
    "Cyprinus carpio": {"family": "Cyprinidae", "habitat": "Freshwater"},
    "Danio rerio": {"family": "Cyprinidae", "habitat": "Freshwater"},
    "Dicentrarchus labrax": {"family": "Moronidae", "habitat": "Marine"},
    "Gadus morhua": {"family": "Gadidae", "habitat": "Marine"},
    "Ictalurus furcatus": {"family": "Ictaluridae", "habitat": "Freshwater"},
    "Ictalurus punctatus": {"family": "Ictaluridae", "habitat": "Freshwater"},
    "Leiarius marmoratus": {"family": "Pimelodidae", "habitat": "Freshwater"},
    "Melanogrammus aeglefinus": {"family": "Gadidae", "habitat": "Marine"},
    "Merluccius merluccius": {"family": "Merlucciidae", "habitat": "Marine"},
    "Oncorhynchus mykiss": {"family": "Salmonidae", "habitat": "Diadromous"},
    "Oreochromis niloticus": {"family": "Cichlidae", "habitat": "Freshwater"},
    "Oreochromis sp.": {"family": "Cichlidae", "habitat": "Freshwater"},
    "Oryzias latipes": {"family": "Adrianichthyidae", "habitat": "Freshwater"},
    "Piaractus brachypomus": {"family": "Serrasalmidae", "habitat": "Freshwater"},
    "Polyodon spathula": {"family": "Polyodontidae", "habitat": "Freshwater"},
    "Prochilodus brevis": {"family": "Prochilodontidae", "habitat": "Freshwater"},
    "Rhamdia quelen": {"family": "Heptapteridae", "habitat": "Freshwater"},
    "Salmo salar": {"family": "Salmonidae", "habitat": "Diadromous"},
    "Salvelinus fontinalis": {"family": "Salmonidae", "habitat": "Freshwater"},
    "Sarotherodon melanotheron heudelotii": {"family": "Cichlidae", "habitat": "Estuarine"},
    "Scaphirhynchus platorynchus": {"family": "Acipenseridae", "habitat": "Freshwater"},
    "Scophthalmus maximus": {"family": "Scophthalmidae", "habitat": "Marine"},
    "Silurus glanis": {"family": "Siluridae", "habitat": "Freshwater"},
    "Sparus aurata": {"family": "Sparidae", "habitat": "Marine"},
    "Takifugu alboplumbeus": {"family": "Tetraodontidae", "habitat": "Marine"}
}

def main():
    raw_dir = Path(__file__).parent.parent / "data" / "raw"
    json_files = glob.glob(str(raw_dir / "*.json"))
    
    updated = 0
    for file_path in json_files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            if "species_latin" in data:
                species = data["species_latin"]
                if species in species_meta:
                    data["family"] = species_meta[species]["family"]
                    data["habitat"] = species_meta[species]["habitat"]
                    
                    with open(file_path, "w", encoding="utf-8") as f:
                        json.dump(data, f, indent=2)
                    updated += 1
                else:
                    print(f"Warning: Species '{species}' not found in mapping.")
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            
    print(f"Successfully added metadata to {updated} curves.")

if __name__ == "__main__":
    main()
