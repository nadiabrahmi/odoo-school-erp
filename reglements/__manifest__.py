# -*- coding: utf-8 -*-
{
    'name': "Paiements et Règlements",

    'summary': """
        Gérez vos paiements  """,

    'description': """
        Long description of module's purpose
    """,

    'author': "Nadia",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/12.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Gestion des écoles',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'mail', 'inscriptions', 'transport'],

    # always loadeds
    'data': [
        'security/ir.model.access.csv',
        'report/reglement_card.xml',
        'views/reglement_views.xml',
        'report/report_reglement.xml',
        'views/paiements_views.xml',
        'views/annee_reglement_views.xml',
        # 'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'application': True,
    'auto_install': False,
}