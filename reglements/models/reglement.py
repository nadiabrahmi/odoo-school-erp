# -*- coding: utf-8 -*-
from datetime import datetime

from odoo import models, fields, api, exceptions
from odoo.exceptions import ValidationError
from odoo.fields import Date


class Reglement(models.Model):
    _name = 'reglements.reglement'
    _order = 'annee_scolaire_id desc'
    _sql_constraints = [
        ('ref_unique',
         'unique (reference)',
         'réference doit etre unique'),
        ('reglement_unique', 'unique(annee_scolaire_id, inscription_id)',
         'vous avez déja créer une règlement cette année')]

    reference = fields.Char('Référence', required=True,  default=lambda self: self.env['ir.sequence'].next_by_code('increment_your_field'))
    annee_scolaire_id = fields.Many2one(comodel_name='inscriptions.anneescolaire', required=True)
    inscription_id = fields.Many2one(comodel_name='inscriptions.inscription', required=True)
    paiements_ids = fields.One2many(comodel_name='reglements.paiement', inverse_name='reglement_id', readonly=True)

    @api.onchange('annee_scolaire_id')
    def onchange_annee_id(self):
        for fil in self:
            return {'domain': {'inscription_id': [('annee_scolaire_id', '=', fil.annee_scolaire_id.id)]}}

    @api.multi
    def name_get(self):
        result = []
        for pai in self:
            if pai.inscription_id:
                name = ' [Règlement ' + pai.annee_scolaire_id.annee + '] ' + pai.inscription_id.eleve_id.l_name
                result.append((pai.id, name))
        return result

    @api.multi
    def suivi_paiement(self):
        self.ensure_one()
        ctx = {
            'default_model': 'reglements.paiement',
            'default_reglement_id': self.id,
            'default_composition_model': 'comment',
        }
        return {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'reglements.paiement',
            'target': 'new',
            'context': ctx,
        }

    @api.multi
    def nouvel_reglement(self):
        self.ensure_one()
        ctx = {
            'default_model': 'reglements.reglement',
            'default_inscription_id': self.inscription_id.id,
            'default_composition_model': 'comment',
        }
        return {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'reglements.reglement',
            'target': 'new',
            'context': ctx,
        }


class InscriptionInherit(models.Model):
    _inherit = 'inscriptions.inscription'

    @api.multi
    def open_reglement(self):
        return {
            'name': 'Règlements',
            'domain': [('inscription_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'reglements.reglement',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }


