from functools import lru_cache
from src.core import BRANDS, PROMPTS

@lru_cache(maxsize=1)
def load_model():
    import torch
    from transformers import CLIPModel, CLIPProcessor
    name = 'openai/clip-vit-base-patch32'
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    return CLIPModel.from_pretrained(name).to(device).eval(), CLIPProcessor.from_pretrained(name), device

def classify(image, prompts=None):
    prompts = PROMPTS if prompts is None else prompts
    names = list(prompts)
    if len(names) < 2: raise ValueError("Cadastre pelo menos dois produtos.")
    import torch
    model, processor, device = load_model()
    inputs = processor(text=[prompts[b] for b in names], images=image.convert('RGB'), return_tensors='pt', padding=True).to(device)
    with torch.inference_mode():
        scores = model(**inputs).logits_per_image.softmax(dim=1)[0].cpu().tolist()
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    return names[order[0]], scores[order[0]], scores[order[0]]-scores[order[1]], dict(zip(names,scores))


EXTRA = {'Arroz': ['sealed retail bag of white rice', 'Brazilian supermarket rice package'], 'Feijão': ['retail bag of dried beans', 'package of black or pinto beans'], 'Açúcar': ['retail package of granulated sugar', 'Brazilian supermarket sugar bag'], 'Farinha': ['retail bag of wheat flour', 'packaged flour for cooking'], 'Macarrão': ['retail package of uncooked pasta', 'bag or box of spaghetti or noodles'], 'Leite': ['UHT milk carton with commercial label', 'retail bottle or carton of dairy milk'], 'Iogurte': ['packaged yogurt in a plastic cup or bottle', 'commercial dairy yogurt container'], 'Manteiga': ['wrapped butter or retail butter tub', 'commercial dairy butter package'], 'Queijo': ['packaged cheese slices or block', 'retail cheese with commercial label'], 'Requeijão': ['Brazilian creamy cheese spread in a jar', 'retail requeijao cheese spread cup'], 'Coca-Cola': ['Coca-Cola branded soft drink bottle or can', 'Coca-Cola branded soda multipack'], 'Pepsi': ['Pepsi branded soft drink bottle or can', 'Pepsi branded soda multipack'], 'Fanta': ['Fanta branded soft drink bottle or can', 'Fanta branded soda multipack'], 'Sprite': ['Sprite branded soft drink bottle or can', 'Sprite branded soda multipack'], 'Guaraná Antarctica': ['Guaraná Antarctica branded soft drink bottle or can', 'Guaraná Antarctica branded soda multipack'], 'Pilão': ['Pilão brand retail coffee bag', 'Pilão branded roasted ground coffee packaging'], 'Melitta': ['Melitta brand retail coffee bag', 'Melitta branded roasted ground coffee packaging'], '3 Corações': ['3 Corações brand retail coffee bag', '3 Corações branded roasted ground coffee packaging'], 'Caboclo': ['Caboclo brand retail coffee bag', 'Caboclo branded roasted ground coffee packaging'], 'Café do Ponto': ['Café do Ponto brand retail coffee bag', 'Café do Ponto branded roasted ground coffee packaging'], 'Banana': ['fresh banana fruit', 'banana fruit in a grocery store'], 'Maçã': ['fresh apple fruit', 'apple fruit in a grocery store'], 'Laranja': ['fresh orange fruit', 'orange fruit in a grocery store'], 'Abacaxi': ['fresh pineapple fruit', 'pineapple fruit in a grocery store'], 'Mamão': ['fresh papaya fruit', 'papaya fruit in a grocery store'], 'Chinelo Havaianas': ['Havaianas branded flip flop sandals', 'pair of Havaianas rubber sandals']}

def ensemble_prompts(prompts):
    return {name: [base]+["a photo of "+x for x in EXTRA.get(name, [])] for name,base in prompts.items()}

def classify_ensemble(image, prompts):
    import torch
    import torch.nn.functional as F
    model, processor, device = load_model()
    names=list(prompts)
    if len(names)<2: raise ValueError("Cadastre pelo menos dois produtos.")
    groups=[v if isinstance(v,list) else [v] for v in prompts.values()]
    inputs=processor(text=[t for g in groups for t in g], images=image.convert("RGB"), return_tensors="pt", padding=True).to(device)
    with torch.inference_mode():
        out=model(**inputs)
        text=F.normalize(out.text_embeds,dim=-1)
        centers=torch.stack([F.normalize(g.mean(dim=0),dim=0) for g in text.split([len(g) for g in groups])])
        scores=(model.logit_scale.exp()*F.normalize(out.image_embeds,dim=-1)@centers.T).softmax(dim=-1)[0].cpu().tolist()
    order=sorted(range(len(scores)),key=lambda i:scores[i],reverse=True)
    return names[order[0]],scores[order[0]],scores[order[0]]-scores[order[1]],dict(zip(names,scores))
