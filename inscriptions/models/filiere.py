
from odoo import models, fields, api

class inscriptionsFiliere(models.Model):
    _name = 'inscriptions.filiere'
    _rec_name = 'fil_name'

    fil_name = fields.Char('Nom')
    code = fields.Char('Code')
    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau')
    niveau = fields.Char(related='niveau_id.niv_name', string="Niveau")
    classe_id = fields.Many2one(comodel_name='inscriptions.classe')
    matieres_ids = fields.Many2many(comodel_name='inscriptions.matieres',
                                   relation='fil_mat_rel',
                                   column1='fil_name',
                                   column2='mat_name')
    # matieres_ids = fields.One2many(comodel_name='inscriptions.matieres', inverse_name='filiere_id')
    groupes_ids = fields.One2many(comodel_name='inscriptions.groupe', inverse_name='filiere_id')

    @api.onchange('niveau_id')
    def onchange_matieres2_id(self):
        for fil in self:
            return {
                'domain': {'matieres_ids': [('niveau_id', '=', self.niveau_id.id)]}}

    @api.onchange('niveau_id')
    def onchange_classe_id(self):
        for niv in self:
            return {'domain': {'classe_id': [('niveau_id', '=', niv.niveau_id.id)]}}

    @api.multi
    def open_groupes(self):
        return {
            'name': 'Groupes',
            'domain': [('filiere_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'inscriptions.groupe',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }