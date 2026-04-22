from odoo import models, fields, api, exceptions


class inscriptionsMatires(models.Model):
    _name = 'inscriptions.matieres'
    _rec_name = 'mat_name'
    _order = 'mat_name'

    mat_name = fields.Char('Nom')
    code = fields.Char('Code')
    categorie_id = fields.Many2one(comodel_name='inscriptions.categorie')
    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau', string="Niveau")
    niveau = fields.Char(related='niveau_id.niv_name', string="Niveau")
    classes_ids = fields.Many2many(comodel_name='inscriptions.classe',
                                   relation='clss_mat_rel',
                                   column1='mat_name',
                                   column2='name')
    filieres_ids = fields.Many2many(comodel_name='inscriptions.filiere',
                                    relation='fil_mat_rel',
                                    column1='mat_name',
                                    column2='fil_name')
    professeurs_ids = fields.One2many(comodel_name='hr.employee', inverse_name='matiere_id', readonly=True)

    @api.onchange('classe_id')
    def onchange_filiere_id(self):
        for fil in self:
            return {'domain': {'filiere_id': [('classe_id', '=', fil.classe_id.id)]}}

    @api.onchange('niveau_id')
    def onchange_classe_id(self):
        for niv in self:
            return {'domain': {'classes_ids': [('niveau_id', '=', niv.niveau_id.id)]}}


class inscriptionsMatiresCategories(models.Model):
    _name = 'inscriptions.categorie'
    _rec_name = 'name'

    name = fields.Char('Nom')
    matieres_ids = fields.One2many(comodel_name='inscriptions.matieres', inverse_name='categorie_id')