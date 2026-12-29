from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from pathlib import Path
out=Path(__file__).with_name('INCIDENT-POSTMORTEM.pdf')
navy=colors.HexColor('#17354c'); teal=colors.HexColor('#067d71'); gray=colors.HexColor('#45576a'); pale=colors.HexColor('#edf4f8')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='Lead',fontName='Helvetica',fontSize=11.2,leading=16,textColor=gray,spaceAfter=10))
styles.add(ParagraphStyle(name='Big',fontName='Helvetica-Bold',fontSize=25,leading=29,textColor=navy,spaceAfter=12))
styles.add(ParagraphStyle(name='Section',fontName='Helvetica-Bold',fontSize=14,leading=18,textColor=teal,spaceBefore=12,spaceAfter=6))
styles.add(ParagraphStyle(name='BodyX',fontName='Helvetica',fontSize=10.5,leading=15,textColor=navy,spaceAfter=8))
styles.add(ParagraphStyle(name='SmallX',fontName='Helvetica',fontSize=9.3,leading=13,textColor=navy))
styles.add(ParagraphStyle(name='WhiteX',fontName='Helvetica-Bold',fontSize=10,leading=13,textColor=colors.white))
story=[]
def p(t,style='BodyX'): return Paragraph(t,styles[style])
def title(t,s): story.extend([p(t,'Big'),p(s,'Lead')])
def h(t):story.append(p(t,'Section'))
def body(t):story.append(p(t))
def table(rows,widths):
    values=[[p(str(c),'WhiteX' if i==0 else 'SmallX') for c in row] for i,row in enumerate(rows)]
    t=Table(values,colWidths=[x*mm for x in widths],repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,pale]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8)]))
    story.extend([t,Spacer(1,6)])
title('Incident postmortem','Fictional EDXSO studio incident | Blameless analysis | Assignment 1, Task 5')
table([['Impact','Duration','Detection gap'],['312 failed generations; credits not yet refunded','10:20 to 14:10 IST = 3h 50m','First complaint 12:40 IST; 2h 20m after failures began']],[58,58,58])
h('Summary and customer impact')
body('A manually released frontend build was configured to call a localhost API rather than the production backend. Every Generate Video action failed while sign-ups continued. Credits continued to be deducted even though video generation failed. The previous release was restored at 14:10 IST. The supplied scenario states 312 failed generations, not necessarily 312 unique users. The amount of credits and number of unique users are unknown and must be reconciled from records.')
h('Timeline (IST)')
table([['Time','Event'],['10:05','Frontend version deployed manually.'],['10:20','All Generate Video clicks fail; credits are still deducted.'],['12:40','First customer complaint arrives by WhatsApp.'],['13:30','Developer identifies the frontend calling http://localhost:8000/api.'],['14:10','Old release restored manually; failed generation credits outstanding.']],[30,144])
h('Root cause and contributing factors')
body('Direct cause: an invalid API base URL reached production. Contributing control gaps: environment configuration was not validated, deployment lacked automated end-to-end release checks and a known-good rollback workflow, generation success was not linked atomically to credit settlement, and operational monitoring did not detect the broken user journey. These are system and process gaps, not individual blame.')
story.append(PageBreak())
title('Detection and recovery','What the team should do when generation fails but sign-ups continue.')
h('Containment and diagnosis')
body('Assign an incident commander and record the first observed failure. Pause new generation submissions if credit integrity is uncertain. Preserve the release ID, frontend configuration, API and worker logs, failed job records, and credit transactions. Check the browser network route and confirm expected API origin. Restore the last known-good release or correct the configuration; then confirm health and a full generation test before reopening traffic.')
h('Credit reconciliation and refund plan')
body('1. Define the incident window from 10:20 to 14:10 IST (extend it if logs show prior or later failures). Export generation attempts and credit debits with user ID, job ID, amount, timestamp and completion outcome. Restrict access to authorized support and finance staff.')
body('2. Join debit transactions to failed or missing jobs using the job ID or reliable correlation ID. Exclude successfully delivered generations and already-refunded transactions. Deduplicate retries; identify ambiguous cases for manual review rather than guessing.')
body('3. Create an auditable refund proposal with unique idempotency key per original debit, affected account and exact deducted amount. Obtain finance/incident-owner approval. Execute credits through a transaction-safe adjustment ledger, not by deleting rows.')
body('4. Compare pre/post balances, verify one refund for each eligible debit, reconcile the total affected amount with the finance ledger, and document exceptions. Notify affected users individually without exposing other customer data. Support team tracks unresolved claims.')
h('Detection gap')
body('Sign-ups alone did not represent the video-generation journey. Monitoring should include a synthetic check of the served frontend API configuration, API reachability, job creation and result status, queue health, failure ratio and successful credit reconciliation. An alert must page an owner with an actionable runbook; a dashboard alone is not sufficient.')
h('Local demo evidence and limits')
body('The implemented independent probe checks the served frontend API base and same-origin health every 10 seconds. Prometheus scrapes/evaluates at 10-second intervals and requires a 40-second failure. A controlled wrong-base deployment triggered FrontendApiContractBroken; rollback returned it to inactive. Configured detection budget is below five minutes under normal conditions; exact elapsed detection time was not measured. The demo simulates work and uses synthetic credits; it does not reproduce real customer billing.')
story.append(PageBreak())
title('Corrective actions','Prioritized actions for prevention, detection, credit integrity and communication.')
table([['Priority / owner','Action','Verification criteria'],
['P0 Platform','Validate same-origin production API base at build and deploy; reject localhost unless local environment.','Wrong-config build/deployment rejected.'],
['P0 Backend','Reserve credits in a transaction; settle only after successful job, unique ledger keyed by job ID.','Duplicate/retry tests and failed-job refund release pass.'],
['P0 SRE / observability','Synthetic journey health checks and paging alerts; monitor failures, latency, queues and worker.','Fault injection produces actionable alert within 5 minutes; record timestamps.'],
['P0 Finance / support','Reconcile all incident records, issue idempotent refunds, communicate affected-user recovery.','Signed reconciliation and exceptions list; refunds verified.'],
['P1 Release engineering','Automate CI security & integration tests, immutable versioned releases and documented rollback.','Bad config or failed gate blocks release; rollback rehearsal succeeds.'],
['P1 QA','Add end-to-end production smoke test for sign-up, generation, status and credit settlement; use synthetic data.','Canary smoke test run on each release.'],
['P1 Security','Restrict internal routes, validate access, enforce least privilege and scan dependencies/images.','Authorization isolation and scan gates reviewed.'],
['P2 Incident commander','Define escalation, owner rotation, communications cadence and postmortem review.','Runbook accessible and tabletop drill completed.']],[38,78,58])
h('Follow-up and accountability')
body('Owners listed are proposed team roles, not specific identified people. P0 means immediate, P1 next release cycle, P2 planned improvement. Incident commander tracks closure with evidence, assigns real owners and dates, and escalates unresolved risk. The assignment has no production access, so these are corrective recommendations, not claims that EDXSO deployed them.')
def footer(c,doc):
    w,h=A4;c.setStrokeColor(colors.HexColor('#d2dce4'));c.line(18*mm,17*mm,w-18*mm,17*mm);c.setFont('Helvetica',8.5);c.setFillColor(gray);c.drawString(18*mm,11*mm,'EDXSO assignment | Fictional incident scenario');c.drawRightString(w-18*mm,11*mm,str(doc.page))
doc=SimpleDocTemplate(str(out),pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=17*mm,bottomMargin=23*mm)
doc.build(story,onFirstPage=footer,onLaterPages=footer)
