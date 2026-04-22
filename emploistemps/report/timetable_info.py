# See LICENSE file for full copyright and licensing details.

from odoo import models, api


class ReportTimetableInfo(models.AbstractModel):
    _name = 'report.emploistemps.report_timetable'
    _description = "Timetable details"

    @api.model
    def _get_timetable(self, timetable_id):
        timetable_detail = []
        self._cr.execute('''select t.start,t.end_time, m.mat_name as matiere, 
                        t.jour, s.name as sl, t.salle, t.enseignant_id, st.name as
                        teacher, t.matiere_id  
                        from emploistemps_emploitempsline t, inscriptions_matieres  m,
                        hr_employee st, inscriptions_salle s
                        where t.table_id = %s and
                        t.matiere_id= m.id and t.enseignant_id=st.id and t.salle=s.id
                        group by start, end_time, jour, s.name, t.salle, m.mat_name,
                        t.enseignant_id, t.matiere_id, st.name
                        order by start''', tuple([timetable_id.id]))
        res = self._cr.dictfetchall()
        self._cr.execute('''select start, end_time from emploistemps_emploitempsline
                        where table_id=%s group by start, end_time
                        order by start''', tuple([timetable_id.id]))
        time_data = self._cr.dictfetchall()
        for time_detail in time_data:
            for data in res:
                if ((time_detail['start'] == data['start']) and
                        (time_detail['end_time'] == data['end_time'])):
                    td = data['teacher'] + '\n' + data['matiere'] + '\n' + data['sl']
                    time_detail[data['jour']] = td
            timetable_detail.append(time_detail)
        return timetable_detail

    @api.model
    def _get_report_values(self, docids, data=None):
        timetable_report = self.env['ir.actions.report']._get_report_from_name(
            'emploistemps.report_timetable')
        docs = self.env['emploistemps.emploitemps'].browse(docids)
        return {
            'doc_ids': docids,
            'docs': docs,
            'doc_model': timetable_report.model,
            'data': data,
            'get_timetable': self._get_timetable
        }
