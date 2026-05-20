export type FirmConfig = {
  firmId: string;
  firmName: string;
  vapiAssistantId: string;
  practiceAreas: string[];
  calComLink: string;
  airtableBaseId: string;
  emergencyTransferNumber: string;
  businessHours: string;
  timezone: string;
  legalMindAiEnabled: boolean;
};

export const DEMO_FIRM: FirmConfig = {
  firmId: 'demo-firm',
  firmName: 'Demo Law Group',
  vapiAssistantId: '',
  practiceAreas: ['PI', 'Family', 'Criminal', 'Immigration', 'Estate', 'Business'],
  calComLink: 'https://cal.com/your-firm/consult',
  airtableBaseId: '',
  emergencyTransferNumber: '+15555550100',
  businessHours: 'Mon–Fri 9am–5pm',
  timezone: 'America/New_York',
  legalMindAiEnabled: true,
};
