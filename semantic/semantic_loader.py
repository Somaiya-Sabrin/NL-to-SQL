import yaml

def load_yaml(path):
    with open(path, "r") as f:
        return yaml.safe_load(f)

def load_semantic_layer():
    return {
        "schema": load_yaml("semantic/schema.yml"),
        "relationships": load_yaml("semantic/relationships.yml")
    }
