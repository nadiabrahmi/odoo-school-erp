from odoo import models, fields, api,  exceptions


class Examens(models.Model):
    _name = 'evaluations.examen'

    type_id = fields.Many2one(comodel_name='evaluations.examen.type', required=True)
    numero = fields.Integer('Numéro')
    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau')
    niveau = fields.Char(related='niveau_id.niv_name')
    date = fields.Datetime('Date', required=True)
    annee_scolaire_id = fields.Many2one(comodel_name='inscriptions.anneescolaire')
    classe = fields.Many2one(comodel_name='inscriptions.classe')
    filiere = fields.Many2one(comodel_name='inscriptions.filiere')
    matiere_id = fields.Many2one(comodel_name='inscriptions.matieres', required=True)
    duree = fields.Float('Durée')
    coefficient = fields.Integer('Coefficient')
    matieres_ids = fields.Many2many(related='filiere.matieres_ids')
    matieres_ids2 = fields.Many2many(related='classe.matieres_ids')
    notes_ids = fields.One2many(comodel_name='evaluations.note', inverse_name='examen_id')

    # définir nom d'enregistrement
    @api.multi
    def name_get(self):
        result = []
        for res in self:
            name = '[' + res.type_id.nom + ']' + res.matiere_id.mat_name
            result.append((res.id, name))
        return result

    # récupérer les matières d'un niveau
    @api.onchange('niveau_id')
    def onchange_matiere_id(self):
        for fil in self:
            return {'domain': {'matiere_id': [('niveau_id', '=', fil.niveau_id.id)]}}

    # récupérer les classes d'un niveau
    @api.onchange('niveau_id')
    def onchange_classe_id(self):
        for niv in self:
            return {'domain': {'classe': [('niveau_id', '=', niv.niveau_id.id)]}}

    # récupérer les filières d'une classe
    @api.onchange('classe')
    def onchange_filiere_id(self):
        for fil in self:
            return {'domain': {'filiere': [('classe_id', '=', fil.classe.id)]}}

    # contraintes sur les matières
    @api.one
    @api.constrains('matiere_id', 'matieres_ids2', 'matieres_ids')
    def onchange_mat_id(self):
        if self.matieres_ids:
            if self.matiere_id not in self.matieres_ids:
                raise exceptions.ValidationError('ce classe n\'étudie pas cette matière !')
        elif self.matieres_ids2:
            if self.matiere_id not in self.matieres_ids2:
                raise exceptions.ValidationError('ce classe n\'étudie pas cette matière !')


class ExamensType(models.Model):
    _name = 'evaluations.examen.type'
    _rec_name = 'nom'

    nom = fields.Char('Type d\'examen', required=True)