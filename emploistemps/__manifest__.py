# -*- coding: utf-8 -*-
{
    'name': "Time Table",

    'summary': """
        Gérez vos emplois du temps facilement""",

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
    'depends': ['base', 'inscriptions', 'hr'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/emploisTemps_views.xml',
        'report/timetable_card.xml',
        'report/report.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'application': True,
    'auto_install': False,
}