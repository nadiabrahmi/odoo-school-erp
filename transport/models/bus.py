from datetime import date

from odoo import models, fields, api, exceptions
import time


class Bus(models.Model):
    _name = 'transport.bus'

    active = fields.Boolean('Active', default=True, track_visibility="onchange")
    license_plate = fields.Char(track_visibility="onchange", string='Matricule')
    model_id = fields.Many2one('transport.modele', 'Model',
                               track_visibility="onchange", required=True, help='Model du bus')
    brand_id = fields.Many2one('transport.modele.brand', 'Marque', related="model_id.brand_id", store=True,
                               readonly=False)
    image = fields.Binary(related='model_id.image', string="Logo", readonly=False)
    fuel_type = fields.Selection([
        ('gasoline', 'Gasoline'),
        ('diesel', 'Diesel'),
        ('lpg', 'LPG'),
        ('electric', 'Electrique'),
        ('hybrid', 'Hybride')
    ], 'Energie')
    capacite = fields.Integer('Nombre de places')
    transmission = fields.Selection([('manual', 'Manuel'), ('automatic', 'Automatique')], 'Transmission',
                                    help='Transmission utilisé par la véhicle')
    horsepower = fields.Integer()
    power = fields.Integer('Puissance', help='Puissance dans kW de la véhicle')
    co2 = fields.Float('Emissions de CO2 ',)
    doors = fields.Integer('Nombre de portes', help='Nombre de portes', default=5)
    destination = fields.Text('Adresse de destination')
    currency_id = fields.Many2one('res.currency', string='Devise',
                                  default=lambda self: self.env.user.company_id.currency_id)
    frais = fields.Monetary('Frais Transport')
    date_mise_service = fields.Date(string='Date Mise en Service', default=date.today())
    chauffeurs_ids = fields.One2many(comodel_name='hr.employee', inverse_name='bus_id')
    accomp_ids = fields.One2many(comodel_name='hr.employee', inverse_name='bus_id')

    # définir nom de l'enregistrement
    @api.multi
    @api.depends('model_id.brand_id.name', 'model_id.name', 'license_plate')
    def name_get(self):
        result = []
        for record in self:
            name = record.model_id.brand_id.name + '/' + record.model_id.name + '/' + record.license_plate
            result.append((record.id, name))
        return result

    # récupérer chauffeur d'bus
    @api.multi
    def open_chauffeur(self):
        return {
            'name': 'Chauffeur',
            'domain': [('bus_id', '=', self.id), ('job_id', '=', 'Chauffeur')],
            'view_type': 'form',
            'res_model': 'hr.employee',
            'view_id': False,
            'view_mode': 'kanban,tree,form',
            'type': 'ir.actions.act_window',
        }

    # récupérer accompagnantes d'bus
    @api.multi
    def open_accompagnante(self):
        return {
            'name': 'Accompagnante',
            'domain': [('bus_id', '=', self.id), ('job_id', '=', 'Accompagnantes')],
            'view_type': 'form',
            'res_model': 'hr.employee',
            'view_id': False,
            'view_mode': 'kanban,tree,form',
            'type': 'ir.actions.act_window',
        }


class EmployeesInherit(models.Model):
    _inherit = 'hr.employee'

    # completer la classe employées du module hr
    bus_id = fields.Many2one(comodel_name='transport.bus')
