# -*- coding: utf-8 -*-
{
    'name': "Inscription scolaire",

    'summary': """
        Gérez vos différents services administratifs de votre école, élèves, inscriptions, groupes...""",

    'description': """
        Services d inscription de l ecole
    """,

    'author': "Nadia",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/12.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Gestion des écoles',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'mail', 'hr'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'security/security.xml',
        'views/anneeScolaire_views.xml',
        'views/classes_views.xml',
        'views/filiere_views.xml',
        'views/niveau_views.xml',
        'views/matieres_views.xml',
        'views/inscription_views.xml',
        'views/groupe_views.xml',
        'report/report.xml',
        'report/releve_card.xml',
        'report/Attestation_Inscription.xml',
        'report/Bulletin_card.xml',
        'report/Bulletin_card_s2.xml',
        'views/eleve_views.xml',
        'report/eleve_card.xml',
        'views/parent_views.xml',
        'views/remise_views.xml',
        'views/salle_views.xml',
        # 'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'application': True,
    'auto_install': False,
}
