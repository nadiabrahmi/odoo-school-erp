# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


# class Myschool(http.Controller):
#     @http.route('/inscriptions/eleves/', website=True, auth='public')
#     def school_eleve(self, **kw):
#         return request.render('inscriptions.eleve_page', {})
#         return "Hello, world, hello students !!!!"
#
#     @http.route('/myschool/myschool/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

    # @http.route('/myschool/myschool/eleves/', auth='public')
    # def list(self, **kw):
    #     return http.request.render('myschool.listing', {
    #         'root': '/myschool/myschool',
    #         'objects': http.request.env['myschool.eleve'].search([]),
    #     })
    #
    # @http.route('/myschool/myschool/objects/<model("myschool.groupe"):obj>/', auth='public')
    # def object(self, obj, **kw):
    #     return http.request.render('myschool.groupe', {
    #         'object': obj
    #     })
