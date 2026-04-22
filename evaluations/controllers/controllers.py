# -*- coding: utf-8 -*-
from odoo import http

# class Evaluations(http.Controller):
#     @http.route('/evaluations/evaluations/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/evaluations/evaluations/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('evaluations.listing', {
#             'root': '/evaluations/evaluations',
#             'objects': http.request.env['evaluations.evaluations'].search([]),
#         })

#     @http.route('/evaluations/evaluations/objects/<model("evaluations.evaluations"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('evaluations.object', {
#             'object': obj
#         })