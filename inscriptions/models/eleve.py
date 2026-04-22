# -*- coding: utf-8 -*-
from datetime import date

from xlsxwriter import relationships

from odoo import models, fields, api, exceptions
from odoo.exceptions import ValidationError
from odoo.modules.module import get_module_resource
import base64
from odoo import tools

class Eleve(models.Model):
    _name = 'inscriptions.eleve'
    _sql_constraints = [
                    ('cne_unique',
                     'UNIQUE(cne)',
                     'cne doit etre unique'),
                    ]

    @api.multi
    @api.model
    def _default_image(self):
        image_path = get_module_resource('inscriptions', 'static/src/img', 'default_image.png')
        return tools.image_resize_image_big(base64.b64encode(open(image_path, 'rb').read()))

    photo = fields.Binary("Photo", attachment=True, store=True, default=_default_image,
                          help="This field holds the image used for as companyLogo")
    l_name = fields.Char('Nom', required=True)
    f_name = fields.Char('Prénom', required=True)
    nom_complet = fields.Char(compute='get_name_complet')
    date = fields.Date('Date Naissance', required=True)
    email = fields.Char('Email')
    age = fields.Integer(compute='_compute_student_age', string='Age',
                         readonly=True)
    ville = fields.Char('Lieu de Naissance', required=True)
    cne = fields.Char('CNE')
    sexe = fields.Selection([('Masculin', 'Masculin'), ('Feminin', 'Feminin')], required=True)
    remise_id = fields.Many2one(comodel_name='inscriptions.remise')
    remise = fields.Float(related='remise_id.remise')
    remise_id2 = fields.Many2one(comodel_name='inscriptions.remise')
    remise2 = fields.Float(related='remise_id2.remise')
    parent_id = fields.Many2one(comodel_name='inscriptions.parent', required=True)
    etat_sanitaire = fields.Selection([('Bonne', 'Bonne'), ('Endicape', 'Endicape'),
                                       ('Déficence Auditive', 'Déficence Auditive'),
                                       ('Déficence Visuelle', 'Déficence Visuelle'),
                                       ('Problèmes d\'Elocution', 'Problèmes d\'Elocution'),
                                       ('Autres', 'Autres')])
    comportement = fields.Selection([('Normal', 'Normal'), ('Violant', 'Violant'),
                                     ('isolationniste', 'isolationniste'), ('Non-Chalant', 'Non-Chalant')])
    file1 = fields.Binary("Télécharger un fichier")
    file1_name = fields.Char('Fichier')
    color = fields.Integer('Color Index', compute='change_color_on_kanban')
    company_id = fields.Many2one(comodel_name='res.company',  default=lambda self: self.env.user.company_id)
    eleve_id1 = fields.Many2one('inscriptions.eleve', 'Elève ID', )
    inscriptions_ids = fields.One2many(comodel_name='inscriptions.inscription', inverse_name='eleve_id', readonly=True)

    @api.one
    def change_color_on_kanban(self):
        for record in self:
            color = 0
            if record.sexe == 'Feminin':
                color = 21
            elif record.sexe == 'Masculin':
                color = 7
            else:
                color = 9
            record.color = color

    @api.multi
    def name_get(self):
        result = []
        for elev in self:
            name = ' ' + elev.l_name + ' ' + elev.f_name
            result.append((elev.id, name))
        return result

    @api.multi
    def get_name_complet(self):
        for elev in self:
            name = ' ' + elev.l_name + ' ' + elev.f_name
            self.nom_complet = name

    @api.depends('date')
    def _compute_student_age(self):
        '''Method to calculate student age'''
        current_dt = date.today()
        for rec in self:
            if rec.date:
                start = rec.date
                age_calc = ((current_dt - start).days / 365)
                # Age should be greater than 0
                if age_calc > 0.0:
                    rec.age = age_calc

    # @api.multi
    # def nouvel_inscription(self):
    #     self.ensure_one()
    #     ctx = {
    #         'default_model': 'inscriptions.inscription',
    #         'default_eleve_id': self.id,
    #         'default_composition_model': 'comment',
    #     }
    #     return {
    #         'type': 'ir.actions.act_window',
    #         'view_type': 'form',
    #         'view_mode': 'form',
    #         'res_model': 'inscriptions.inscription',
    #         'target': 'new',
    #         'context': ctx,
    #     }

    @api.model
    def create(self, vals):
        eleve_id = super(Eleve, self).create(vals)
        user_obj = self.env['res.users']
        user_vals = {'name': eleve_id.nom_complet,
                     'login': eleve_id.email,
                     'email': eleve_id.email,
                     'image': eleve_id.photo,
                     }
        ctx_vals = {'eleve_create': True,
                    'company_id': eleve_id.company_id.id}
        user_id = user_obj.with_context(ctx_vals).create(user_vals)
        eleve_id.eleve_id1.write({'user_id': user_id.id})
        return eleve_id