# -*- coding: utf-8 -*-

from odoo import models, fields, api


class AnneeScolaireInherit(models.Model):
    _inherit = 'inscriptions.anneescolaire'

    reglements_ids = fields.One2many(comodel_name='reglements.reglement', inverse_name='annee_scolaire_id')

    @api.multi
    def open_reglement(self):
        return {
            'name': 'Règlements',
            'domain': [('annee_scolaire_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'reglements.reglement',
            'view_id': False,
            'view_mode': 'tree,form,graph',
            'type': 'ir.actions.act_window',
        }
