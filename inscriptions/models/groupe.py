
from odoo import models, fields, api, exceptions


class inscriptionsGroupe(models.Model):
    _name = 'inscriptions.groupe'
    _rec_name = 'gr_name'

    gr_name = fields.Char('Nom', required=True)
    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau')
    niveau = fields.Char(related='niveau_id.niv_name', string="Niveau")
    filiere_id = fields.Many2one(comodel_name='inscriptions.filiere')
    classe_id = fields.Many2one(comodel_name='inscriptions.classe')
    matieres_ids = fields.Many2many(related='filiere_id.matieres_ids')
    matieres_ids2 = fields.Many2many(related='classe_id.matieres_ids')
    # professeurs_ids = fields.Many2many(comodel_name='hr.employee',
    #                                    relation='groupe_empl_rel',
    #                                    column1='gr_name',
    #                                    column2='name')
    inscriptions_ids = fields.One2many(comodel_name='inscriptions.inscription', inverse_name='groupe_id')
    nombre_eleves = fields.Integer(compute='get_number_students')

    @api.depends('inscriptions_ids')
    def get_number_students(self):
        self.nombre_eleves = len(self.inscriptions_ids)

    # emplois_ids = fields.One2many(comodel_name='timetable.emploitemps', inverse_name='groupe_id')
    # evaluations_ids = fields.One2many(comodel_name='inscriptions.evaluation', inverse_name='groupe')

    # @api.multi
    # @api.onchange('niveau_id')
    # def onchange_pro_id(self):
    #     for fil in self:
    #         return {'domain': {'professeurs_ids': [('job_title', '=', 'Enseignant'), ('niveau_id', '=', fil.niveau_id.id)]}}
    #
    # @api.one
    # @api.constrains('professeurs_ids', 'niveau_id')
    # def check_mat_prof(self):
    #     for rec in self.professeurs_ids:
    #         if rec.niveau_id != self.niveau_id:
    #             raise Warning('Enseignant érronné !')

    # @api.one
    # @api.constrains('emplois_ids')
    # def check_number_of_days(self):
    #     if len(self.emplois_ids) < 6:
    #         raise Warning('vous n avez pas encore terminer la plannification')

    @api.one
    @api.constrains('inscriptions_ids')
    def check_number_of_students(self):
        if len(self.inscriptions_ids) > 20:
            raise exceptions.ValidationError('Le nombre des élèves ne doit pas dépassé 20')

    # @api.one
    # @api.constrains('professeurs_ids', 'matieres_ids2', 'matieres_ids')
    # def check_pofessors(self):
    #     if self.matieres_ids2:
    #         for i in self.professeurs_ids:
    #             if i.matiere_id not in self.matieres_ids2:
    #                 raise exceptions.ValidationError('changez enseigants ! cette matière n existe pas ')
    #     if self.matieres_ids:
    #         for i in self.professeurs_ids:
    #             if i.matiere_id not in self.matieres_ids:
    #                 raise exceptions.ValidationError('changez enseigants ! cette matière n existe pas ')

    # @api.one
    # @api.constrains('professeurs_ids')
    # def check_number_of_pofessors(self):
    #     matieres = []
    #     for rec in self.professeurs_ids:
    #         matieres.append(rec.matiere_id)
    #     for i in matieres:
    #         if matieres.count(i) > 1:
    #             raise exceptions.ValidationError('l enseignant de cette matière existe déja')

    @api.onchange('niveau_id')
    def onchange_classe_id(self):
        for niv in self:
            return {'domain': {'classe_id': [('niveau_id', '=', niv.niveau_id.id)]}}

    @api.onchange('classe_id')
    def onchange_filiere_id(self):
        for fil in self:
            return {'domain': {'filiere_id': [('classe_id', '=', fil.classe_id.id)]}}


    @api.multi
    def open_timesheet(self):
        return {
            'name': 'Emploi du temps',
            'domain': [('groupe_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'emploistemps.emploitemps',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }

    @api.multi
    def open_students(self):
        return {
            'name': 'Elèves',
            'domain': [('groupe_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'inscriptions.inscription',
            'view_id': False,
            'view_mode': 'kanban,tree,form',
            'type': 'ir.actions.act_window',
        }
