"""
基层武装工作要事志数据模型
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class GrassrootsArmedWorkRecord(Base):
    """基层武装工作要事志模型"""

    __tablename__ = "grassroots_armed_work_records"

    id = Column(Integer, primary_key=True, index=True)
    serial_number = Column(Integer, unique=True, index=True, comment="序号")

    # 基本时间信息
    year = Column(Integer, nullable=False, comment="年份")
    month = Column(Integer, nullable=False, comment="月份")
    week = Column(Integer, nullable=False, comment="第几周")
    date = Column(String(20), comment="日期")
    reporter = Column(String(50), comment="填报人")

    # 专武干部情况
    director_quota = Column(Integer, default=0, comment="部长编制人数")
    director_current = Column(Integer, default=0, comment="部长现有人数")
    director_leave_days = Column(Integer, default=0, comment="部长请假天数")

    vice_director_quota = Column(Integer, default=0, comment="副部长编制人数")
    vice_director_current = Column(Integer, default=0, comment="副部长现有人数")
    vice_director_leave_days = Column(Integer, default=0, comment="副部长请假天数")

    officer_quota = Column(Integer, default=0, comment="干事编制人数")
    officer_current = Column(Integer, default=0, comment="干事现有人数")
    officer_leave_days = Column(Integer, default=0, comment="干事请假天数")

    # 基层民兵分队情况
    emergency_team_name = Column(
        String(100), default="应急分队", comment="应急力量分队名称"
    )
    emergency_team_quota = Column(Integer, default=0, comment="应急力量编制人数")
    emergency_team_current = Column(Integer, default=0, comment="应急力量在位人数")
    emergency_team_leave = Column(Integer, default=0, comment="应急力量请假情况")

    support_team_name = Column(
        String(100), default="支援分队", comment="支援力量分队名称"
    )
    support_team_quota = Column(Integer, default=0, comment="支援力量编制人数")
    support_team_current = Column(Integer, default=0, comment="支援力量在位人数")
    support_team_leave = Column(Integer, default=0, comment="支援力量请假情况")

    other_team_name = Column(
        String(100), default="其他分队", comment="其他力量分队名称"
    )
    other_team_quota = Column(Integer, default=0, comment="其他力量编制人数")
    other_team_current = Column(Integer, default=0, comment="其他力量在位人数")
    other_team_leave = Column(Integer, default=0, comment="其他力量请假情况")

    # 民兵工作
    militia_organization_progress = Column(Text, comment="民兵组织整顿工作进度")
    militia_training_situation = Column(Text, comment="民兵军事训练情况")

    # 兵员征集
    recruitment_publicity = Column(Text, comment="征兵宣传活动情况")
    military_registration_total = Column(
        Integer, default=0, comment="辖区18周岁男性公民"
    )
    military_registration_registered = Column(Integer, default=0, comment="已登记人数")

    recruitment_task_count = Column(Integer, default=0, comment="征兵任务数")
    recruitment_signup_count = Column(Integer, default=0, comment="报名数")
    recruitment_college_count = Column(Integer, default=0, comment="大学生数")
    recruitment_graduate_count = Column(Integer, default=0, comment="毕业生数")
    recruitment_highschool_count = Column(Integer, default=0, comment="高中生数")

    # 报名情况独立字段
    signup_college_count = Column(Integer, default=0, comment="报名大学生数")
    signup_graduate_count = Column(Integer, default=0, comment="报名毕业生数")
    signup_highschool_count = Column(Integer, default=0, comment="报名高中生数")

    precheck_situation = Column(Text, comment="初审初检情况")
    visit_investigation = Column(Text, comment="走访调查情况")
    farewell_followup = Column(Text, comment="新兵欢送及后续工作")

    # 战备执勤
    duty_team_quota = Column(Integer, default=0, comment="战备值班分队编制")
    duty_team_current = Column(Integer, default=0, comment="战备值班分队在位")
    duty_plan_revised = Column(Boolean, default=False, comment="战备方案是否修订")
    duty_education_count = Column(Integer, default=0, comment="战备教育次数")
    duty_education_person_count = Column(Integer, default=0, comment="战备教育人数")
    equipment_check_rate = Column(Float, default=0.0, comment="战备器材完好率")
    equipment_check_maintained = Column(String(10), default="否", comment="战备器材检查保修（是/否）")

    # 灾害/安全事故/疫情
    disaster_situation = Column(Text, comment="重大灾害、安全事故、重大疫情")
    militia_deployment = Column(Text, comment="动用民兵情况")

    # 动员准备
    mobilization_survey_progress = Column(Text, comment="国防动员潜力调查工作进度")
    mobilization_demand_implementation = Column(
        Text, comment="上级下达动员需求落实情况"
    )
    mobilization_drill = Column(Text, comment="动员演练情况")
    retired_reserve_registration = Column(Text, comment="退役士兵预备役登记情况")
    tech_reserve_registration = Column(Text, comment="技术人员预备役登记情况")
    material_reserve = Column(Text, comment="军民通用物资装备储备情况")

    # 学习教育
    security_check_count = Column(Integer, default=0, comment="安全保密排查次数")
    meeting_count = Column(Integer, default=0, comment="参加例会次数")
    meeting_person_count = Column(Integer, default=0, comment="参加例会人数")
    political_education_count = Column(
        Integer, default=0, comment="基干民兵政治教育次数"
    )
    political_education_person_count = Column(
        Integer, default=0, comment="基干民兵政治教育人数"
    )
    theory_study_count = Column(Integer, default=0, comment="集中理论学习次数")
    theory_study_person_count = Column(Integer, default=0, comment="集中理论学习人数")
    instructor_teaching_count = Column(Integer, default=0, comment="政治教导员授课次数")
    instructor_teaching_person_count = Column(
        Integer, default=0, comment="政治教导员授课人数"
    )

    # 双拥工作
    military_support = Column(Text, comment="拥军优属情况")
    rural_rejuvenation = Column(Text, comment="乡村振兴情况")
    rights_protection = Column(Text, comment="涉军维权情况")
    honor_medal_count = Column(Integer, default=0, comment="挂军属光荣牌数量")
    commendation_count = Column(Integer, default=0, comment="送立功喜报数量")
    defense_education_count = Column(Integer, default=0, comment="组织国防教育活动次数")
    other_activities = Column(Text, comment="其他活动情况")

    # 军事设施保护
    facility_count = Column(Integer, default=0, comment="辖区军事设施数量")
    facility_intact = Column(Boolean, default=True, comment="军事设施是否完好")

    # 系统字段
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )

    @validates("year")
    def validate_year(self, key, year):
        """验证年份"""
        if year is None:
            raise ValueError("年份不能为空")
        if year < 1900 or year > 2100:
            raise ValueError("年份必须在1900-2100之间")
        return year

    @validates("month")
    def validate_month(self, key, month):
        """验证月份"""
        if month is None:
            raise ValueError("月份不能为空")
        if month < 1 or month > 12:
            raise ValueError("月份必须在1-12之间")
        return month

    @validates("week")
    def validate_week(self, key, week):
        """验证周数"""
        if week is None:
            raise ValueError("周数不能为空")
        if week < 1 or week > 5:
            raise ValueError("周数必须在1-5之间")
        return week

    def __repr__(self):
        return f"<GrassrootsArmedWorkRecord(id={self.id}, year={self.year}, month={self.month}, week={self.week}, reporter='{self.reporter}')>"

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "serial_number": self.serial_number,
            "year": self.year,
            "month": self.month,
            "week": self.week,
            "date": self.date,
            "reporter": self.reporter,
            # 专武干部情况
            "director_quota": self.director_quota,
            "director_current": self.director_current,
            "director_leave_days": self.director_leave_days,
            "vice_director_quota": self.vice_director_quota,
            "vice_director_current": self.vice_director_current,
            "vice_director_leave_days": self.vice_director_leave_days,
            "officer_quota": self.officer_quota,
            "officer_current": self.officer_current,
            "officer_leave_days": self.officer_leave_days,
            # 基层民兵分队情况
            "emergency_team_name": self.emergency_team_name,
            "emergency_team_quota": self.emergency_team_quota,
            "emergency_team_current": self.emergency_team_current,
            "emergency_team_leave": self.emergency_team_leave,
            "support_team_name": self.support_team_name,
            "support_team_quota": self.support_team_quota,
            "support_team_current": self.support_team_current,
            "support_team_leave": self.support_team_leave,
            "other_team_name": self.other_team_name,
            "other_team_quota": self.other_team_quota,
            "other_team_current": self.other_team_current,
            "other_team_leave": self.other_team_leave,
            # 各类工作情况
            "militia_organization_progress": self.militia_organization_progress,
            "militia_training_situation": self.militia_training_situation,
            "recruitment_publicity": self.recruitment_publicity,
            "military_registration_total": self.military_registration_total,
            "military_registration_registered": self.military_registration_registered,
            "recruitment_task_count": self.recruitment_task_count,
            "recruitment_signup_count": self.recruitment_signup_count,
            "recruitment_college_count": self.recruitment_college_count,
            "recruitment_graduate_count": self.recruitment_graduate_count,
            "recruitment_highschool_count": self.recruitment_highschool_count,
            "signup_college_count": self.signup_college_count,
            "signup_graduate_count": self.signup_graduate_count,
            "signup_highschool_count": self.signup_highschool_count,
            "precheck_situation": self.precheck_situation,
            "visit_investigation": self.visit_investigation,
            "farewell_followup": self.farewell_followup,
            "duty_team_quota": self.duty_team_quota,
            "duty_team_current": self.duty_team_current,
            "duty_plan_revised": self.duty_plan_revised,
            "duty_education_count": self.duty_education_count,
            "duty_education_person_count": self.duty_education_person_count,
            "equipment_check_rate": self.equipment_check_rate,
            "equipment_check_maintained": self.equipment_check_maintained,
            "disaster_situation": self.disaster_situation,
            "militia_deployment": self.militia_deployment,
            "mobilization_survey_progress": self.mobilization_survey_progress,
            "mobilization_demand_implementation": self.mobilization_demand_implementation,
            "mobilization_drill": self.mobilization_drill,
            "retired_reserve_registration": self.retired_reserve_registration,
            "tech_reserve_registration": self.tech_reserve_registration,
            "material_reserve": self.material_reserve,
            "security_check_count": self.security_check_count,
            "meeting_count": self.meeting_count,
            "meeting_person_count": self.meeting_person_count,
            "political_education_count": self.political_education_count,
            "political_education_person_count": self.political_education_person_count,
            "theory_study_count": self.theory_study_count,
            "theory_study_person_count": self.theory_study_person_count,
            "instructor_teaching_count": self.instructor_teaching_count,
            "instructor_teaching_person_count": self.instructor_teaching_person_count,
            "military_support": self.military_support,
            "rural_rejuvenation": self.rural_rejuvenation,
            "rights_protection": self.rights_protection,
            "honor_medal_count": self.honor_medal_count,
            "commendation_count": self.commendation_count,
            "defense_education_count": self.defense_education_count,
            "other_activities": self.other_activities,
            "facility_count": self.facility_count,
            "facility_intact": self.facility_intact,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    @property
    def emergency_team_rate(self) -> float:
        """应急力量在位率"""
        if self.emergency_team_quota == 0:
            return 0.0
        return (self.emergency_team_current / self.emergency_team_quota) * 100

    @property
    def support_team_rate(self) -> float:
        """支援力量在位率"""
        if self.support_team_quota == 0:
            return 0.0
        return (self.support_team_current / self.support_team_quota) * 100

    @property
    def other_team_rate(self) -> float:
        """其他力量在位率"""
        if self.other_team_quota == 0:
            return 0.0
        return (self.other_team_current / self.other_team_quota) * 100

    @property
    def duty_team_rate(self) -> float:
        """战备值班分队在位率"""
        if self.duty_team_quota == 0:
            return 0.0
        return (self.duty_team_current / self.duty_team_quota) * 100

    @property
    def military_registration_rate(self) -> float:
        """兵役登记率"""
        if self.military_registration_total == 0:
            return 0.0
        return (
            self.military_registration_registered / self.military_registration_total
        ) * 100
