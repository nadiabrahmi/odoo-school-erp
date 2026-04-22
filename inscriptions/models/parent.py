# -*- coding: utf-8 -*-

from odoo import models, fields, api


class Parent(models.Model):
    _name = 'inscriptions.parent'
    _sql_constraints = [
             ('cni_unique',
              'UNIQUE(cni)',
              'CNI doit etre unique'),
    ]

    l_name = fields.Char('Nom', required=True)
    f_name = fields.Char('Prénom', required=True)
    nom_complet = fields.Char(compute='get_name_complet')
    cni = fields.Char('CNI')
    adresse = fields.Text('Adresse')
    telephonne = fields.Char('Téléphone')
    email = fields.Char('Email')
    sexe = fields.Selection([('Masculin', 'Masculin'), ('Feminin', 'Feminin')], required=True)
    color = fields.Integer('Color Index', compute='change_color_on_kanban')
    fonction = fields.Char()
    company_id = fields.Many2one(comodel_name='res.company',  default=lambda self: self.env.user.company_id)
    parent_id1 = fields.Many2one('inscriptions.parent', 'Parent ID', )
    compte = fields.Many2one('res.partner.bank', 'Compte Bancaire')

    eleves_ids = fields.One2many(comodel_name='inscriptions.eleve', inverse_name='parent_id', readonly=True)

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
    def get_name_complet(self):
        for elev in self:
            name = ' ' + elev.l_name + ' ' + elev.f_name
            self.nom_complet = name

    @api.multi
    def name_get(self):
        result = []
        for par in self:
            name = ' ' + par.l_name + ' ' + par.f_name
            result.append((par.id, name))
        return result

    @api.model
    def create(self, vals):
        parent_id = super(Parent, self).create(vals)
        user_obj = self.env['res.users']
        user_vals = {'name':  parent_id.nom_complet,
                     'login': parent_id.email,
                     'email': parent_id.email,
                     }
        ctx_vals = {'parent_create': True,
                    'company_id': parent_id.company_id.id}
        user_id = user_obj.with_context(ctx_vals).create(user_vals)
        parent_id.parent_id1.write({'user_id': user_id.id})
        return parent_id