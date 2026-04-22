# -*- coding: utf-8 -*-

from odoo import models, fields, api, exceptions


class Evaluation(models.Model):
    _name = 'evaluations.evaluation'

    num = fields.Char('Numéro')
    duree = fields.Float('Durée')
    date = fields.Datetime('Date', required=True)
    annee_scolaire_id = fields.Many2one(comodel_name='inscriptions.anneescolaire')
    semestre_id = fields.Many2one(comodel_name='inscriptions.semsetre')
    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau')
    niveau = fields.Char(related='niveau_id.niv_name')
    classe = fields.Many2one(comodel_name='inscriptions.classe')
    filiere = fields.Many2one(comodel_name='inscriptions.filiere')
    groupe = fields.Many2one(comodel_name='inscriptions.groupe')
    unite_id = fields.Many2one(comodel_name='evaluations.unite', domain="[('matiere_id', '=', matiere_id)]")
    matieres_ids = fields.Many2many(related='filiere.matieres_ids')
    matieres_ids2 = fields.Many2many(related='classe.matieres_ids')
    matiere_id = fields.Many2one(comodel_name='inscriptions.matieres')
    matiere = fields.Char(related='matiere_id.mat_name')
    notes_ids = fields.One2many(comodel_name='evaluations.note', inverse_name='evaluation_id')
    coefficient = fields.Integer('Coefficient')

    # définir le nom de l'enregistrement
    @api.multi
    def name_get(self):
        result = []
        for res in self:
            name = '[Evaluation ' + res.num + ']' + res.matiere + res.semestre_id.name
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

    # récupérer les semestres d'une année scolaire
    @api.onchange('annee_scolaire_id')
    def onchange_semestre_id(self):
        for niv in self:
            return {'domain': {'semestre_id': [('annee_id', '=', niv.annee_scolaire_id.id)]}}

    # récupérer les filières d'un classe
    @api.onchange('classe')
    def onchange_filiere_id(self):
        for fil in self:
            return {'domain': {'filiere': [('classe_id', '=', fil.classe.id)]}}

    # @api.onchange('notes_ids')
    # def complete_info(self):
    #     for rec in self.notes_ids:
    #         rec.niveau_id = self.niveau_id
    #         rec.classe_id = self.classe
    #         rec.matiere_id = self.matiere_id

    # définir contraintes sur la matière
    @api.one
    @api.constrains('matiere_id', 'matieres_ids2', 'matieres_ids')
    def onchange_mat_id(self):
        if self.matieres_ids:
            if self.matiere_id not in self.matieres_ids:
                raise exceptions.ValidationError('ce classe n\'étudie pas cette matière !')
        elif self.matieres_ids2:
            if self.matiere_id not in self.matieres_ids2:
                raise exceptions.ValidationError('ce classe n\'étudie pas cette matière !')

    # récupérer les groupes d'une classe ou d'une filière
    @api.onchange('classe', 'filiere')
    def onchange_groupe_id(self):
        if self.niveau != 'Lycée':
            for clss in self:
                return {'domain': {'groupe': [('classe_id', '=', clss.classe.id)]}}
        if self.niveau == 'Lycée':
            for fil in self:
                return {'domain': {'groupe': [('filiere_id', '=', fil.filiere.id)]}}

    # afficher les notes d'un évaluation
    @api.multi
    def open_notes(self):
        return {
            'name': 'Notes',
            'domain': [('evaluation_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'evaluations.note',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }


class EvaluationUnite(models.Model):
    _name = 'evaluations.unite'
    _rec_name = 'name'

    name = fields.Char('Unité')
    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau')
    matiere_id = fields.Many2one(comodel_name='inscriptions.matieres')
    evaluations_ids = fields.One2many(comodel_name='evaluations.evaluation', inverse_name='unite_id')

    # récupérer les matières d'un niveau
    @api.onchange('niveau_id')
    def onchange_niveau_id(self):
        for fil in self:
            return {'domain': {'matiere_id': [('niveau_id', '=', fil.niveau_id.id)]}}


class GroupeInherit(models.Model):
    _inherit = 'inscriptions.groupe'

    # ouvrir les évaluations d'un groupe
    @api.multi
    def open_evaluation(self):
        return {
            'name': 'Evaluation',
            'domain': [('groupe', '=', self.id)],
            'view_type': 'form',
            'res_model': 'evaluations.evaluation',
            'view_id': False,
            'view_mode': 'tree,form',
            'context': '{"search_default_group_by_classe" : True,"search_default_group_by_matiere" : True}',
            'type': 'ir.actions.act_window',
        }


class SemestreInherit(models.Model):
    _inherit = 'inscriptions.semsetre'

    evaluations_ids = fields.One2many(comodel_name='evaluations.evaluation', inverse_name='semestre_id')
