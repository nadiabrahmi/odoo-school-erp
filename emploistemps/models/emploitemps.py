from datetime import date

from odoo import models, fields, api, exceptions
from odoo.exceptions import ValidationError


class EmploisTemps(models.Model):
    _name = 'emploistemps.emploitemps'
    _rec_name = 'annee_scolaire_id'
    _order = 'annee_scolaire_id desc'
    _sql_constraints = [
        ('anne_unique', 'unique (annee_scolaire_id, groupe_id)',
         'Ce groupe a déjà un emploi cette année ! ')
    ]

    annee_scolaire_id = fields.Many2one(comodel_name='inscriptions.anneescolaire')
    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau')
    niveau = fields.Char(related='niveau_id.niv_name', string="Niveau")
    classe_id = fields.Many2one(comodel_name='inscriptions.classe')
    filiere_id = fields.Many2one(comodel_name='inscriptions.filiere')
    groupe_id = fields.Many2one(comodel_name='inscriptions.groupe')
    group = fields.Char(related='groupe_id.gr_name', string="Groupe")
    tables_ids = fields.One2many(comodel_name='emploistemps.emploitempsline', inverse_name='table_id')

    # récupérer les classes d'un niveau
    @api.onchange('niveau_id')
    def onchange_classe_id(self):
        for niv in self:
            return {'domain': {'classe_id': [('niveau_id', '=', niv.niveau_id.id)]}}

    # récupérer les groupes d'un filière ou d'une classe
    @api.onchange('classe_id', 'filiere_id')
    def onchange_groupe_id(self):
        if self.niveau != 'Lycée':
            for clss in self:
                return {'domain': {'groupe_id': [('classe_id', '=', clss.classe_id.id)]}}
        if self.niveau == 'Lycée':
            for fil in self:
                return {'domain': {'groupe_id': [('filiere_id', '=', fil.filiere_id.id)]}}

    # récupérer les filières d'un classe
    @api.onchange('classe_id')
    def onchange_filiere_id(self):
        for fil in self:
            return {'domain': {'filiere_id': [('classe_id', '=', fil.classe_id.id)]}}

    # définir les contraintes sur l'emploi du temps
    @api.constrains('tables_ids')
    def _check_lecture(self):
        '''Method to check same lecture is not assigned on same day'''
        domain = [('table_id', 'in', self.ids)]
        line_ids = self.env['emploistemps.emploitempsline'].search(domain)
        for rec in line_ids:
            records = [rec_check.id for rec_check in line_ids
                       if (rec.jour == rec_check.jour and
                           rec.start == rec_check.start and
                           rec.end_time == rec_check.end_time and
                           rec.enseignant_id.id == rec.enseignant_id.id)]
            if len(records) > 1:
                raise ValidationError('''vous pouvez pas définir une séance dans le même
                                         heure %s  et le même jour %s pour l'enseignant
                                            %s..!''') % (rec.start,
                                                         rec.jour,
                                                         rec.enseignant_id.name)
            # Checks if time is greater than 24 hours than raise error
            if rec.start < 8:
                raise ValidationError('''Heure début doit être 08:00 ou plus !''')
            if rec.end_time > 18:
                raise ValidationError('''Heure de fin doit être moin de
                                          18:00  !''')
        return True


class EmploisLine(models.Model):
    _name = 'emploistemps.emploitempsline'
    _order = 'start  desc'

    table_id = fields.Many2one(comodel_name='emploistemps.emploitemps')
    jour = fields.Selection([('Lundi', 'Lundi'), ('Mardi', 'Mardi'),
                             ('Mercredi', 'Mercredi'), ('Jeudi', 'Jeudi'),
                             ('Vendredi', 'Vendredi'), ('Samedi', 'Samedi')])
    salle = fields.Many2one(comodel_name='inscriptions.salle')
    start = fields.Float('Heure début')
    end_time = fields.Float('Heure de fin')
    annee = fields.Many2one(related='table_id.annee_scolaire_id')
    cla = fields.Many2one(related='table_id.classe_id')
    groupe = fields.Many2one(related='table_id.groupe_id')

    matiere_id = fields.Many2one(comodel_name='inscriptions.matieres', required=True)
    enseignant_id = fields.Many2one(comodel_name='hr.employee', required=True)
    enseigant_name = fields.Char(related='enseignant_id.name')
    niveau = fields.Char(related='table_id.niveau')

    # définir le nom de l'enregistrement'
    @api.multi
    def name_get(self):
        result = []
        for abs in self:
            name = 'Le ' + abs.jour + 'de ' + str(abs.start) + '--> ' + str(abs.end_time)
            result.append((abs.id, name))
        return result

    # récupérer les enseignants d'une matière
    @api.onchange('matiere_id')
    def onchange_prof_id(self):
        for pr in self:
            return {'domain': {'enseignant_id': [('matiere_id', '=', pr.matiere_id.id)]}}

    # récupérer les matères d un niveau
    @api.onchange('jour')
    def onchange_mat_id(self):
        for mat in self:
            return {'domain': {'matiere_id': [('niveau_id', '=', mat.niveau)]}}

    # définir contrainte sur horaire
    @api.one
    @api.constrains('start', 'end_time')
    def check_date_start_end(self):
        if self.end_time < self.start:
            raise exceptions.ValidationError('horaire invalide !!')

    # définir contraintes sur salle et enseignant
    @api.constrains('enseignant_id', 'salle')
    def check_teacher_room(self):
        timetable_rec = self.env['emploistemps.emploitemps'].search([('id', '!=', self.table_id.id)])
        if timetable_rec:
            for data in timetable_rec:
                for record in data.tables_ids:
                    if (self.enseignant_id == record.enseignant_id and
                            self.jour == record.jour and
                            self.start == record.start):
                        raise ValidationError('''Il y a un chevauchement!''')
                    if (self.salle == record.salle and
                            self.start == record.start):
                        raise ValidationError("la salle est occupée.")


class GroupeInherit(models.Model):
    _inherit = 'inscriptions.groupe'

    emplois_ids = fields.One2many(comodel_name='emploistemps.emploitemps', inverse_name='groupe_id')


class EmployeesInherit(models.Model):
    _inherit = 'hr.employee'

    # afficher l'emplois du temps dans la classe emplpyées du module hr
    plannings = fields.One2many(comodel_name='emploistemps.emploitempsline', inverse_name='enseignant_id')
    nombre_heurs = fields.Integer(compute='get_total_time')

    # calculer nombre d'heurs pour un enseigant
    @api.depends('plannings')
    def get_total_time(self):
        som = 0
        for record in self.plannings:
            heure = record.end_time - record.start
            som = som + heure
        self.nombre_heurs = som


class AbsenceInherit(models.Model):
    _inherit = 'inscriptions.absence'

    seance_id = fields.Many2one(comodel_name='emploistemps.emploitempsline', required=True)


class SalleInherit(models.Model):
    _inherit = 'inscriptions.salle'

    emplois_ids = fields.One2many(comodel_name='emploistemps.emploitempsline', inverse_name='salle', readonly=True)