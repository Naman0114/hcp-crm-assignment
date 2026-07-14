from agent import SalesAgent


def test_log_flow_populates_fields():
    agent = SalesAgent()
    result = agent.run('Log interaction for Dr. Smith with positive sentiment and next step follow-up next week')
    assert 'log_interaction' in result['tools_used']
    assert result['updated_fields']['hcp_name'] == 'Dr. Smith'
    assert result['updated_fields']['specialty'] == 'Oncology' or result['updated_fields']['specialty'] == 'Cardiology' or result['updated_fields']['specialty'] == 'Neurology'
    assert 'next_step' in result['updated_fields']


def test_edit_flow_updates_specialty():
    agent = SalesAgent()
    result = agent.run('Edit the specialty to Cardiology and update the notes to discuss reimbursement')
    assert 'edit_interaction' in result['tools_used']
    assert result['updated_fields']['specialty'] == 'Cardiology'
    assert 'notes' in result['updated_fields']
