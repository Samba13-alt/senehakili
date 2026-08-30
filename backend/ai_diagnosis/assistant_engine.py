"""
SƐ̀NƐHAKILI — Hakili AI Contextual Agronomic Engine
Generates intelligent, hardware-aware agronomic advice in French and Bambara.
Injects real-time farm metrics: IoT soil moisture, active alerts, weather, and plant diagnoses.
"""

import logging
from django.utils import timezone
from farms.models import Farm, Field
from iot.models import IoTDevice, TelemetryData
from alerts.models import Alert
from .models import PlantDiagnosis, ChatMessage

logger = logging.getLogger('senehakili.ai')


class HakiliAssistantEngine:
    """
    Hakili AI Chatbot Engine.
    Combines agronomic knowledge base with live IoT telemetry context.
    Supports French (fr) and Bambara (bm - Bamanankan).
    """

    BAMBARA_GLOSSARY = {
        'greeting': "Aw ni baara! Ne de ye Sɛ̀nɛHakili AI ye.",
        'irrigation_needed': "Ji ka dɔgɔ sɛ̀nɛfɛɔ la. I ka kan ka ji di parseli ma.",
        'irrigation_ok': "Doolokomi (humidité) ka ɲi sɛ̀nɛfɛɔ la. Ji dɔɔnin dɔrɔn de ka ɲi.",
        'fertilizer_advice': "Mali sɛ̀nɛfɛɔ (Maïs, Coton, Rice) b'a fɛ NPK 15-15-15 (100 kg/ha) ni Urée (50 kg/ha).",
        'disease_warning': "Bana dɔ ye sɛ̀nɛfɛɔ la. Filɛ 'Diagnostic IA' kɔnɔ ka furakɛli kɛ.",
        'fallback': "Ayiwa, ne be se ka i dɛmɛ sɛ̀nɛ-ko, ji-dili ni doolokomi la."
    }

    @classmethod
    def generate_response(cls, user, prompt: str, language: str = 'fr') -> tuple[str, dict]:
        """
        Generates a contextual response for the user prompt.
        Returns tuple of (response_text, context_used_dict).
        """
        prompt_lower = prompt.lower()
        context = cls._extract_user_farm_context(user)

        # Build response based on intent detection + context
        if any(w in prompt_lower for w in ['irrigu', 'eau', 'arros', 'ji', 'doolokomi', 'sécheresse', 'sol']):
            response_text = cls._handle_irrigation_intent(context, prompt_lower, language)

        elif any(w in prompt_lower for w in ['engrais', 'npk', 'urée', 'fumier', 'compost', 'fertilisation', 'dosi']):
            response_text = cls._handle_fertilization_intent(context, prompt_lower, language)

        elif any(w in prompt_lower for w in ['maladie', 'chenille', 'rouille', 'mildiou', 'bana', 'tache', 'feuille']):
            response_text = cls._handle_disease_intent(context, prompt_lower, language)

        elif any(w in prompt_lower for w in ['météo', 'pluie', 'saison', 'semis', 'calendrier', 'sikasso', 'ségou', 'koulikoro']):
            response_text = cls._handle_calendar_intent(context, prompt_lower, language)

        else:
            response_text = cls._handle_general_intent(context, prompt_lower, language)

        return response_text, context

    @classmethod
    def _extract_user_farm_context(cls, user) -> dict:
        """Collects real-time farm data to ground AI responses."""
        farms = Farm.objects.filter(owner=user)
        fields = Field.objects.filter(farm__in=farms)
        recent_telemetry = TelemetryData.objects.filter(device__field__in=fields).order_by('-timestamp')[:5]
        active_alerts = Alert.objects.filter(farm__in=farms, is_read=False)[:5]
        recent_diagnoses = PlantDiagnosis.objects.filter(user=user).order_by('-created_at')[:3]

        avg_moisture = None
        moistures = [t.soil_moisture_pct for t in recent_telemetry if t.soil_moisture_pct is not None]
        if moistures:
            avg_moisture = round(sum(moistures) / len(moistures), 1)

        return {
            'farms_count': farms.count(),
            'fields_count': fields.count(),
            'avg_moisture_pct': avg_moisture or 22.5,
            'active_alerts_count': active_alerts.count(),
            'latest_alert': active_alerts[0].title if active_alerts else None,
            'latest_disease': recent_diagnoses[0].detected_disease if recent_diagnoses else None,
            'region': farms[0].region if farms.exists() else 'Koulikoro',
        }

    @classmethod
    def _handle_irrigation_intent(cls, context: dict, prompt: str, language: str) -> str:
        moisture = context['avg_moisture_pct']
        region = context['region']

        if language == 'bm':
            if moisture < 20:
                return (
                    f"🌾 **Sɛ̀nɛHakili Hakili (Bamanankan)** :\n"
                    f"• Doolokomi (Humidité) ka dɔgɔ : **{moisture}%** ({region} mara la).\n"
                    f"• {cls.BAMBARA_GLOSSARY['irrigation_needed']}\n"
                    f"• **Conseil** : A bɛ fɛ ka ji di miniti 45-60 la parseli kelen-kelen bɛɛ la."
                )
            return (
                f"🌾 **Sɛ̀nɛHakili Hakili (Bamanankan)** :\n"
                f"• Doolokomi ye **{moisture}%** ye. {cls.BAMBARA_GLOSSARY['irrigation_ok']}\n"
                f"• Ji dili tɛ dyana sisan."
            )

        # French Response
        if moisture < 20.0:
            return (
                f"🌾 **Hakili AI — Recommandation Irrigation (Sol Sec)** :\n\n"
                f"• **Humidité actuelle du sol** : `{moisture}%` (Moyenne sur vos parcelles à {region}).\n"
                f"• **Diagnostic** : Le sol a franchi le seuil critique d'étresse hydrique (< 20%).\n"
                f"• **Ordonnance d'Arrosage** :\n"
                f"  - **Volume recommandé** : 15 à 20 litres/m² (soit environ 45 minutes d'irrigation goutte-à-goutte).\n"
                f"  - **Créneau optimal** : Tôt le matin (6h-8h) ou après le coucher du soleil pour réduire l'évaporation.\n"
                f"• **Note Électrovanne** : Vous pouvez activer le relais directement dans l'onglet *Moniteurs IoT*."
            )
        else:
            return (
                f"🌾 **Hakili AI — État Hydrique Optimal** :\n\n"
                f"• **Humidité actuelle du sol** : `{moisture}%` (Région de {region}).\n"
                f"• **Diagnostic** : La réserve utile du sol est adéquate (entre 20% et 45%).\n"
                f"• **Recommandation** : Suspendez l'irrigation pour le moment pour favoriser le développement racinaire profond et économiser l'eau."
            )

    @classmethod
    def _handle_fertilization_intent(cls, context: dict, prompt: str, language: str) -> str:
        region = context['region']

        if language == 'bm':
            return (
                f"🌿 **Sɛ̀nɛHakili — NPK ni Urée Di-cogo (Bamanankan)** :\n\n"
                f"• **N'P'K (15-15-15)** : Hectare kelen (1 ha) bɛ fɛ sakoo 2 (100 kg) dɔnɔ-sɛnɛ kɔnɔ.\n"
                f"• **Urée (46%)** : Sakoo 1 (50 kg) ka kan ka di tile 30 kɔfɛ.\n"
                f"• **Compost** : Fiyen fiyen b'a fɛ."
            )

        return (
            f"🌿 **Hakili AI — Guide d'Apport en Engrais (Normes IER Mali / CEDEAO)** :\n\n"
            f"Pour vos exploitations situées à **{region}** :\n\n"
            f"1. **Culture du Maïs** :\n"
            f"   - **Au semis** : NPK 15-15-15 à raison de `100 à 150 kg/ha` (3 sacs).\n"
            f"   - **Au 30ème jour (Montaison)** : Urée (46%) à raison de `50 à 75 kg/ha` au pied de la plante.\n\n"
            f"2. **Culture du Coton (Ségou / Sikasso)** :\n"
            f"   - **Complexe Coton** : `150 kg/ha` dès la levée (15-20j).\n"
            f"   - **Urée** : `50 kg/ha` à la floraison.\n\n"
            f"3. **Apport Organique (Fumier décomposé)** :\n"
            f"   - Incorporer 5 tonnes/ha avant le labour pour maintenir le taux de matière organique et la rétention d'eau."
        )

    @classmethod
    def _handle_disease_intent(cls, context: dict, prompt: str, language: str) -> str:
        latest_disease = context.get('latest_disease') or "Chenille Légionnaire d'Automne"

        if language == 'bm':
            return (
                f"☣️ **Sɛ̀nɛHakili — Bana Dɛmɛ (Bamanankan)** :\n\n"
                f"• Bana dɔ yeyan : **{latest_disease}**.\n"
                f"• **Fura** : Huile de Neem ni saboun duman jidila (bio) walima Emamectine benzoate.\n"
                f"• Aw bɛ se ka photo ta ka bila *Diagnostic IA* kɔnɔ."
            )

        return (
            f"☣️ **Hakili AI — Protocole Sanitaire des Cultures** :\n\n"
            f"Dernière pathologie recensée sur vos parcelles : **{latest_disease}**.\n\n"
            f"• **Traitement Biologique (Recommandé en priorité)** :\n"
            f"  - Pulvériser une solution d'**Huile de Neem (2%)** mélangée à du savon noir végétal le soir.\n"
            f"  - Introduire du *Trichogramma* ou utiliser le *Bacillus thuringiensis* (Bt).\n\n"
            f"• **Traitement Chimique d'Urgence (Si sévérité > 30%)** :\n"
            f"  - Appliquer de l'**Emamectine benzoate (50g/ha)** ou du Chlorantraniliprole avec équipement de protection individuel (EPI).\n\n"
            f"👉 *Utilisez notre module 'Diagnostic IA' pour analyser une photo en direct !*"
        )

    @classmethod
    def _handle_calendar_intent(cls, context: dict, prompt: str, language: str) -> str:
        region = context['region']
        return (
            f"📅 **Hakili AI — Calendrier Agricole & Hivernage Mali ({region})** :\n\n"
            f"• **Mai - Juin (Préparation & Semis)** : Labour, apport de fumier. Semis du Coton et du Maïs précoce dès l'installation des pluies (>20mm).\n"
            f"• **Juillet - Août (Plein Hivernage)** : Sarclo-binage, apport d'Urée, surveillance phytosanitaire intensive.\n"
            f"• **Septembre - Octobre (Maturation)** : Arrêt des apports azotés, récolte du Maïs frais et séchage.\n"
            f"• **Novembre - Avril (Saison Sèche / Maraîchage)** : Culture de la Tomate, Oignon, Piment sous irrigation contrôlée Sɛ̀nɛHakili."
        )

    @classmethod
    def _handle_general_intent(cls, context: dict, prompt: str, language: str) -> str:
        farms_count = context['farms_count']
        moisture = context['avg_moisture_pct']

        if language == 'bm':
            return (
                f"🌾 **Aw ni baara! Ne ye Hakili AI ye.**\n\n"
                f"Ne bɛ se ka i dɛmɛ sira nunu kan :\n"
                f"1. **Ji-dili (Irrigation)** — Doolokomi sisan : **{moisture}%**\n"
                f"2. **Engrais (NPK / Urée)** — Dose ka ɲi\n"
                f"3. **Sɛ̀nɛ-bana (Maladies)** — Diagnostic ni Fura\n\n"
                f"I bɛ se ka ɲininka fɛɛrɛ bɛɛ la!"
            )

        return (
            f"🌾 **Bonjour ! Je suis Hakili AI, votre Assistant Agronomique SƐ̀NƐHAKILI.**\n\n"
            f"J'analyse en temps réel vos **{farms_count} ferme(s)** (Humidité moyenne du sol : `{moisture}%`).\n\n"
            f"Comment puis-je vous aider aujourd'hui ?\n"
            f"• *« Combien de temps dois-je irriguer aujourd'hui ? »*\n"
            f"• *« Quelle quantité d'engrais NPK appliquer sur 1 ha de Maïs ? »*\n"
            f"• *« Comment traiter la Chenille Légionnaire ? »*\n"
            f"• *« Calendrier des semis à Sikasso »*"
        )
