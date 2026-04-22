# -*- coding: utf-8 -*-
from odoo import http

# class Reglements(http.Controller):
#     @http.route('/reglements/reglements/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/reglements/reglements/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('reglements.listing', {
#             'root': '/reglements/reglements',
#             'objects': http.request.env['reglements.reglements'].search([]),
#         })

#     @http.route('/reglements/reglements/objects/<model("reglements.reglements"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('reglements.object', {
#             'object': obj
#         })