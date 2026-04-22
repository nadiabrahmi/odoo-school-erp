# -*- coding: utf-8 -*-

from odoo import models, fields, api


class Categorie(models.Model):
    _name = 'bibliotheque.categorie'
    _rec_name = 'name'

    photo = fields.Binary("Image", attachment=True, store=True)
    name = fields.Char('Catégorie')
    code = fields.Char('Code')
    nb_livre = fields.Integer('Nombre de livres', compute='get_number_books')
    description = fields.Text()
    livres_ids = fields.One2many(comodel_name='bibliotheque.livre', inverse_name='categorie_id')

    # calculer nombre de livres
    @api.one
    def get_number_books(self):
        self.nb_livre = len(self.livres_ids)

    # acceder aux livres de chaque catécorie
    @api.multi
    def open_livres(self):
        return {
            'name': 'Livres',
            'domain': [('categorie_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'bibliotheque.livre',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }
