import importlib.util
import hashlib
import os
from cyclonedx.model.bom import Bom
from cyclonedx.model.component import Component, ComponentType
from cyclonedx.model import Property
from cyclonedx.output.json import Json
from cyclonedx.schema import SchemaVersion

AI_LIBRARIES = ['torch', 'transformers']

PRETRAINED_MODELS = [
    {'framework': 'torch', 'model_name': 'resnet50', 'weights_path': 'resnet50.pth', 'dataset': 'ImageNet'},
]

def hash_file(filepath):
    if not os.path.exists(filepath):
        return None
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def detect_hardware():
    try:
        import torch
        if torch.cuda.is_available():
            return 'GPU'
    except ImportError:
        pass
    return 'CPU'

def main():
    bom = Bom()
    for lib in AI_LIBRARIES:
        if importlib.util.find_spec(lib):
            version = __import__(lib).__version__
            comp = Component(
                name=lib,
                version=version,
                type=ComponentType.LIBRARY
            )
            comp.properties.add(Property(name='ai:framework', value=lib))
            bom.components.add(comp)
    for model in PRETRAINED_MODELS:
        comp = Component(
            name=model['model_name'],
            version='unknown',
            type=ComponentType.APPLICATION
        )
        comp.properties.add(Property(name='ai:framework', value=model['framework']))
        comp.properties.add(Property(name='ai:dataset', value=model['dataset']))
        comp.properties.add(Property(name='ai:weights_path', value=model['weights_path']))
        hashval = hash_file(model['weights_path'])
        if hashval:
            comp.properties.add(Property(name='ai:weights_hash', value=hashval))
        comp.properties.add(Property(name='ai:hardware', value=detect_hardware()))
        bom.components.add(comp)
    outputter = Json(bom)
    outputter.schema_version_enum = SchemaVersion.V1_5
    with open('ai_aware_sbom.json', 'w') as f:
        f.write(outputter.output_as_string())
    print('AI-aware SBOM generated as ai_aware_sbom.json')

if __name__ == "__main__":
    main()
