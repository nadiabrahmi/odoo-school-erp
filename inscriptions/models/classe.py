from odoo import models, fields, api, exceptions


class inscriptionsClasse(models.Model):
    _name = 'inscriptions.classe'
    _inherit = 'mail.thread'
    _order = 'code'
    _rec_name = 'name'
    _sql_constraints = [
                ('code_unique',
                 'UNIQUE(code)',
                 'Le Code doit etre unique'),
    ]

    name = fields.Char('Nom')
    code = fields.Integer('Numéro')
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.user.company_id.currency_id, string='Devise')
    frais = fields.Monetary('Frais Scolarité')
    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau')
    niveau = fields.Char(related='niveau_id.niv_name', string="niveau")
    inscrptions_ids = fields.One2many(comodel_name='inscriptions.inscription', inverse_name='classe_id')
    matieres_ids = fields.Many2many(comodel_name='inscriptions.matieres',
                                    relation='clss_mat_rel',
                                    column1='name',
                                    column2='mat_name')

    # récupérer les matières d'un niveau particulier
    @api.onchange('niveau_id')
    def onchange_matieres_id(self):
        for fil in self:
            return {
                'domain': {'matieres_ids': [('niveau_id', '=', self.niveau_id.id)]}}

    # contraintes sur le nombre de matières d'un classe
    @api.one
    @api.constrains('matieres_ids')
    def check_number_of_subjects(self):
        if len(self.matieres_ids) > 8:
            raise exceptions.ValidationError('Le nombre des matières ne doit pas dépassé 8')

    # ouvrir les groupes d'une classe'
    @api.multi
    def open_groupes(self):
        return {
            'name': 'Groupes',
            'domain': [('classe_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'inscriptions.groupe',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }

    # ouvrir les filières d'une classe
    @api.multi
    def open_filieres(self):
        return {
            'name': 'Filières',
            'domain': [('classe_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'inscriptions.filiere',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }