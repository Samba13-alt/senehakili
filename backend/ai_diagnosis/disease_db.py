"""
SƐ̀NƐHAKILI — Comprehensive Malian Crop Disease Database
Contains detailed agronomic diagnostic data for major Malian crops:
- Maize (Maïs)
- Rice (Riz)
- Cotton (Coton)
- Tomato (Tomate)
Includes symptoms, biological treatment, chemical treatment, and preventive measures.
"""

MALI_CROP_DISEASE_DB = {
    'maize': {
        'FALL_ARMYWORM': {
            'id': 'maize_fall_armyworm',
            'name': 'Chenille Légionnaire d\'Automne',
            'scientific_name': 'Spodoptera frugiperda',
            'severity_baseline': 'HIGH',
            'symptoms': (
                'Trous irréguliers et déchiquetures sur les jeunes feuilles. '
                'Dépôt abondant de sciure brunâtre et d\'excréments dans le cornet du plant. '
                'Destruction rapide du bourgeon terminal en 24 à 48 heures.'
            ),
            'bio_treatment': (
                '• Pulvériser du Bacillus thuringiensis (Bt) à la tombée du jour.\n'
                '• Appliquer de l\'huile de Neem purifiée (50 mL pour 10L d\'eau) au cœur du cornet.\n'
                '• Épandre de la cendre de bois ou du sable fin dans le cornet pour asphyxier les jeunes chenilles.'
            ),
            'chem_treatment': (
                '• Emamectine Benzoate 5% SG (0.5 g/L d\'eau).\n'
                '• Lambda-Cyhalothrine 50 EC (1.5 mL/L).\n'
                '• Intervenir tôt le matin ou tard le soir quand la chenille est active.'
            ),
            'prevention': (
                '• Associer le Maïs avec le Desmodium (Push-Pull).\n'
                '• Installer des pièges à phéromone sexuelle dès le semis.\n'
                '• Éliminer les repousses et pratiquer la rotation avec le Niébé.'
            ),
        },
        'COMMON_RUST': {
            'id': 'maize_common_rust',
            'name': 'Rouille Commune du Maïs',
            'scientific_name': 'Puccinia sorghi',
            'severity_baseline': 'MEDIUM',
            'symptoms': (
                'Pustules surélevées, ovales à allongées, de couleur brun-orangé à rougeâtre '
                'disséminées sur les deux faces de la feuille. Poudre brunâtre se déposant sur les doigts.'
            ),
            'bio_treatment': (
                '• Pulvérisation de décoction de prêle ou d\'extrait d\'ail (effet fongistatique).\n'
                '• Pulvériser du bicarbonate de potassium (5 g/L d\'eau) + savon noir.'
            ),
            'chem_treatment': (
                '• Propiconazole 250 EC (0.5 mL/L d\'eau).\n'
                '• Mancozèbe 80 WP (2.5 g/L) en traitement préventif par temps chaud et humide.'
            ),
            'prevention': (
                '• Utiliser des variétés hybrides résistantes (Koba 102, SAMMAZ 15).\n'
                '• Éviter l\'excès d\'azote qui fragilise les tissus foliaires.'
            ),
        },
        'NORTHERN_LEAF_BLIGHT': {
            'id': 'maize_leaf_blight',
            'name': 'Helminthosporiose du Maïs',
            'scientific_name': 'Exserohilum turcicum',
            'severity_baseline': 'HIGH',
            'symptoms': (
                'Lésions elliptiques gris-vert puis brunes (longues de 2 à 15 cm) en forme de cigare. '
                'Les lésions se rejoignent par temps humide jusqu\'à la nécrose complète de la feuille.'
            ),
            'bio_treatment': (
                '• Pulvérisation de Trichoderma viride en bio-protection foliaire.\n'
                '• Purin d\'ortie ou de tithonia pour renforcer la défense immunitaire de la plante.'
            ),
            'chem_treatment': (
                '• Azoxystrobine + Difenoconazole (1 mL/L d\'eau).\n'
                '• Mancozèbe 80 WP (3 g/L).'
            ),
            'prevention': (
                '• Enfouir les résidus de récolte contaminés après la moisson.\n'
                '• Pratiquer une rotation minimale de 2 ans sans céréales.'
            ),
        },
    },
    'rice': {
        'RICE_BLAST': {
            'id': 'rice_blast',
            'name': 'Pyriculariose du Riz',
            'scientific_name': 'Pyricularia oryzae',
            'severity_baseline': 'HIGH',
            'symptoms': (
                'Taches en forme de fusée ou losange, à centre gris clair et bordure brune à rougeâtre. '
                'Au stade épiaison : cassure et dessèchement du col de la panicule (cou de rotin).'
            ),
            'bio_treatment': (
                '• Extrait foliaire d\'Azadirachta indica (Neem).\n'
                '• Application de silicium soluble pour renforcer l\'épiderme du riz.'
            ),
            'chem_treatment': (
                '• Tricyclazole 75 WP (0.6 g/L d\'eau).\n'
                '• Isoprothiolane 40 EC (1.5 mL/L).'
            ),
            'prevention': (
                '• Éviter le surdosage en engrais azoté (Urée).\n'
                '• Pratiquer un assec temporaire de la rizière.\n'
                '• Semer des variétés résistantes (Gambiaka Kokum, WAB 56-104).'
            ),
        },
        'BACTERIAL_BLIGHT': {
            'id': 'rice_bacterial_blight',
            'name': 'Flétrissement Bactérien du Riz',
            'scientific_name': 'Xanthomonas oryzae pv. oryzae',
            'severity_baseline': 'HIGH',
            'symptoms': (
                'Lesions ondulées jaune-orangé partant de la pointe des feuilles et s\'étendant le long du limbe. '
                'Gouttelettes d\'exsudat bactérien jaunâtre séchant en petites perles sur les lésions.'
            ),
            'bio_treatment': (
                '• Pulvérisation de cuivre sous forme d\'hydroxyde de cuivre ou bouillie bordelaise (10 g/L).\n'
                '• Traitement de semences avec Pseudomonas fluorescens.'
            ),
            'chem_treatment': (
                '• Oxychloride de cuivre 50 WP (3 g/L).\n'
                '• Kasugamycine (2 mL/L).'
            ),
            'prevention': (
                '• Utiliser des semences certifiées exemptes de germes.\n'
                '• Maintenir une lame d\'eau régulière sans submersion prolongée.'
            ),
        },
    },
    'cotton': {
        'ANTHRACNOSE': {
            'id': 'cotton_anthracnose',
            'name': 'Anthracnose du Coton',
            'scientific_name': 'Colletotrichum gossypii',
            'severity_baseline': 'MEDIUM',
            'symptoms': (
                'Petites taches rougeâtres puis brunes circulaires sur cotylédons et jeunes feuilles. '
                'Nécroses et chancres sur tiges. Pourriture des capsules avec dépôts rosâtres.'
            ),
            'bio_treatment': (
                '• Traitement bio des semences à l\'huile essentielle d\'Eucalyptus ou de Cinchona.\n'
                '• Pulvérisation de purin de prêle.'
            ),
            'chem_treatment': (
                '• Carbendazime 50 WP (2 g/L d\'eau).\n'
                '• Traitement préventif des semences au Thirame.'
            ),
            'prevention': (
                '• Brûler les tiges de coton après la récolte (conformément aux directives CMDT).\n'
                '• Respecter le calendrier de semis de la zone cotonnière.'
            ),
        },
        'COTTON_BOLLWORM': {
            'id': 'cotton_bollworm',
            'name': 'Chenille de la Capsule de Coton',
            'scientific_name': 'Helicoverpa armigera',
            'severity_baseline': 'HIGH',
            'symptoms': (
                'Trous circulaires d\'entrée à la base des capsules de coton. '
                'Chute prématurée des boutons floraux et capsules perforées contenant la larve.'
            ),
            'bio_treatment': (
                '• Pulvérisation de NPV (Virus de la polyédrose nucléaire).\n'
                '• Lâcher d\'insects parasitoïdes (Trichogrammes).'
            ),
            'chem_treatment': (
                '• Indoxacarbe 150 EC (0.5 mL/L d\'eau).\n'
                '• Spinetoram (0.4 mL/L).'
            ),
            'prevention': (
                '• Pratiquer le piégeage de masse.\n'
                '• Éliminer les plantes hôtes adventices en bordure de champ.'
            ),
        },
    },
    'tomato': {
        'LATE_BLIGHT': {
            'id': 'tomato_late_blight',
            'name': 'Mildiou de la Tomate',
            'scientific_name': 'Phytophthora infestans',
            'severity_baseline': 'HIGH',
            'symptoms': (
                'Grandes taches huileuses verdâtres puis brunes sur feuilles et tiges. '
                'Feutrage blanc-grisâtre sous la face inférieure par temps humide. Pourriture ferme marbrée sur fruits.'
            ),
            'bio_treatment': (
                '• Application préventive de Bouillie Bordelaise (10 g/L d\'eau).\n'
                '• Pulvériser du lait écumé dilué à 10% (action antiffongique par peroxydase).\n'
                '• Extrait de prêle des champs.'
            ),
            'chem_treatment': (
                '• Métalaxyl + Mancozèbe (Ridomil Gold) 2.5 g/L d\'eau.\n'
                '• Cymoxanil + Mancozèbe (2 g/L).'
            ),
            'prevention': (
                '• Éviter de mouiller le feuillage lors de l\'irrigation.\n'
                '• Tailler les gourmands du bas pour aérer le plant.\n'
                '• Pailler le sol pour éviter les projections de spores.'
            ),
        },
        'TYLCV': {
            'id': 'tomato_tylcv',
            'name': 'Virus des Feuilles Jaunes en Enroulement (TYLCV)',
            'scientific_name': 'Tomato Yellow Leaf Curl Virus',
            'severity_baseline': 'CRITICAL',
            'symptoms': (
                'Rachitisme sévère du plant. Feuilles réduites, jaunies sur les bordures, '
                's\'enroulant vers le haut en forme de cuillère. Avortement massif des fleurs.'
            ),
            'bio_treatment': (
                '• Lutte contre l\'insecte vecteur (Mouche blanche / Bemisia tabaci) :\n'
                '  Pulvériser du savon noir (20 mL/L) ou de l\'huile de Neem.\n'
                '• Installer des pièges gluants jaunes autour de la parcelle.'
            ),
            'chem_treatment': (
                '• Aucun traitement chimique curatif contre le virus lui-même.\n'
                '• Insecide anti-aleyrodides : Imidaclopride 200 SL (0.5 mL/L).'
            ),
            'prevention': (
                '• Utiliser des filets anti-insectes en pépinière.\n'
                '• Arracher et brûler immédiatement les plants infectés.'
            ),
        },
    },
}
