"""Modèle MLflow autonome : une colonne binaire « photo », des scores de défaut."""

import mlflow
import pandas as pd
import torch
from mlflow.pyfunc import PythonModel

from src.candidat import construire_reseau, preparer_photo, scores


class ControleVisuel(PythonModel):
    def load_context(self, context):
        torch.set_num_threads(2)
        etat = torch.load(context.artifacts["poids"], map_location="cpu", weights_only=True)
        reseau = construire_reseau()
        reseau.load_state_dict(etat["extracteur"])
        self.modele = reseau, etat["coefficients"], etat["interception"]

    def predict(self, context, model_input, params=None):
        valeurs = []
        photos = model_input["photo"].tolist()
        for i in range(0, len(photos), 16):
            images = torch.stack([preparer_photo(photo) for photo in photos[i:i + 16]])
            valeurs.extend(scores(self.modele, images))
        return pd.DataFrame({"score_defaut": valeurs}, dtype="float64")


mlflow.models.set_model(ControleVisuel())
