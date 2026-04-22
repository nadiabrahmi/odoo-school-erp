# -*- coding: utf-8 -*-
from datetime import date

from xlsxwriter import relationships

from odoo import models, fields, api, exceptions
from odoo.exceptions import ValidationError
from odoo.modules.module import get_module_resource
import base64
from odoo import tools


class inscriptionsAbsence(models.Model):
    _name = 'inscriptions.absence'

    inscription_id = fields.Many2one(comodel_name='inscriptions.inscription')
    groupe_id = fields.Many2one(related='inscription_id.groupe_id')
    start = fields.Float('de ')
    end_time = fields.Float('jusqu\'à')
    date = fields.Date('Date')
    motif = fields.Char('Motif')
    excuse = fields.Boolean('Absence excusé')

    # récupérer les séance d'un groupe
    @api.onchange('seance_id')
    def onchange_abs_id(self):
        for fil in self:
            return {'domain': {'seance_id': [('groupe', '=', fil.groupe_id.id)]}}
