# -*- coding: utf-8 -*-

from odoo import models, fields, api


class Emprunte(models.Model):
    _name = 'bibliotheque.emprunte'
    _rec_name = 'eleve_id'

    eleve_id = fields.Many2one(comodel_name='inscriptions.eleve')
    livre_id = fields.Many2one(comodel_name='bibliotheque.livre')
    categorie = fields.Many2one(related='livre_id.categorie_id')
    date_emprunte = fields.Datetime('Date Emprunte', required=True, default=lambda self: fields.datetime.now())
    is_adhere = fields.Boolean('Retourné')


class EleveInherit(models.Model):
    _inherit = 'inscriptions.eleve'

    # afficher les livres empruntés par eleve dans classe eleve du module inscriptions
    emprunte_ids = fields.One2many(comodel_name='bibliotheque.emprunte', inverse_name='eleve_id')