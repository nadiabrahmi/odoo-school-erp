# -*- coding: utf-8 -*-

from odoo import models, fields, api


class Remise(models.Model):
    _name = 'inscriptions.remise'
    _rec_name = 'rname'

    rname = fields.Char('Nom')
    remise = fields.Float(String="Remise")

    eleves_ids = fields.One2many(comodel_name='inscriptions.eleve', inverse_name='remise_id')
