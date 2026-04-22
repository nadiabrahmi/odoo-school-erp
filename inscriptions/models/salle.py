from odoo import models, fields, api, exceptions


class inscriptionsSalle(models.Model):
    _name = 'inscriptions.salle'
    _rec_name = 'name'

    name = fields.Char('Salle')
    numero =fields.Integer('Numéro')