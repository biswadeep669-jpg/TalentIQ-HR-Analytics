import os,json
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from analytics_hr import FREE,send,NoAnswer,load,kpi,compare,timing,plan,skills,scenario,consult,labels,rates,ratio,pd,requests

st.set_page_config(page_title='TalentIQ | Recruitment',layout='wide')
st.markdown("""<style>
.block-container{padding-top:2.4rem;max-width:1480px}
[data-testid=stMetric]{padding:14px 18px;border:1px solid #d9e5e9;border-top:3px solid #008775;border-radius:10px;background:#f8fbfb}
[data-testid=stMetricValue]{font-weight:650;font-size:1.75rem}
h1,h2,h3{letter-spacing:-.035em}
</style>""",unsafe_allow_html=True)
navy,teal,gold='#234562','#008575','#BB6426'
def fmt(x,end=''):
    return '—' if pd.isna(x) else f'{x:,.2f}'+end
def money(x):
    return '₹'+fmt(x) if pd.notna(x) else '—'
def cards(items):
    for col,(title,value) in zip(st.columns(len(items)),items):
        col.metric(title,value)
def chart(f,h=350,*,axis='',unit='',monthly=False):
    """Reserve space for labels even when Streamlit resizes a chart column."""
    import textwrap
    trace=f.data[0] if len(f.data) else None
    funnel=trace is not None and trace.type=='funnel'
    horizontal=funnel or (trace is not None and trace.type=='bar' and trace.orientation=='h')
    margin=68
    if horizontal:
        names=list(dict.fromkeys(str(name) for tr in f.data for name in tr.y))
        lines=[textwrap.wrap(name,16,break_long_words=False) for name in names]
        margin=max(80,16+8*max((len(line) for parts in lines for line in parts),default=8))
        f.update_yaxes(type='category',tickmode='array',tickvals=names,
                       ticktext=['<br>'.join(parts) for parts in lines],title_text='')
        h=max(h,108+sum(max(45,19*len(parts)+10) for parts in lines))
    f.update_layout(template='plotly_white',height=max(h,365),
        margin=dict(l=margin,r=30,t=62,b=85,autoexpand=True),
        font=dict(color=navy,size=14),paper_bgcolor='white',plot_bgcolor='white',
        legend=dict(orientation='h',x=0,xanchor='left',y=1.04,yanchor='bottom',font_size=13))
    style=dict(automargin=True,showticklabels=True,tickfont=dict(size=13,color=navy),
        title_standoff=12,title_font=dict(size=14,color=navy),gridcolor='#DCE6ED',
        tickcolor='#849AAF',ticks='outside',ticklen=4)
    f.update_yaxes(**style)
    f.update_xaxes(**style)
    if funnel:
        # Funnel widths are centred, so show counts and percentages directly.
        f.update_xaxes(visible=False)
        f.update_traces(textposition='auto',textfont_size=13)
    elif monthly:
        f.update_xaxes(type='date',title_text='Event month',tickformat='%b<br>%Y',
                       tickangle=0,nticks=6)
        f.update_yaxes(title_text='Event count',rangemode='tozero',tickformat=',d')
    elif horizontal:
        f.update_xaxes(title_text=axis,rangemode='tozero',nticks=5,
                       tickformat=',.0f' if unit=='INR' else None,
                       ticksuffix='%' if unit=='%' else '')
    else:
        f.update_xaxes(type='category',tickangle=-25,title_text='Withdrawal stage')
        f.update_yaxes(title_text='Withdrawals',rangemode='tozero')
    st.plotly_chart(f,width='stretch',theme=None,config={'displaylogo':False,'responsive':True})
def table(df,name):
    st.dataframe(df.round(2),hide_index=True,width='stretch')
    st.download_button('Download '+name+' · CSV',df.to_csv(index=False).encode('utf-8-sig'),name+'.csv','text/csv')
def pick(label,series):
    return st.selectbox(label,['All']+sorted(series.unique()))
try:
    raw,d=load()
except (ValueError,KeyError,OSError) as exc:
    st.error('Check the two project CSV files. '+str(exc))
    st.stop()
pages=['Overview','Funnel & delays','Compare hiring','Workforce planner','Skills gaps','AI consultant']
with st.sidebar:
    st.title('TalentIQ')
    st.caption('RECRUITMENT INTELLIGENCE')
    page=st.radio('Workspace',pages,label_visibility='collapsed')
    st.divider()
    st.markdown('**Reporting scope**')
    for col,label in [('Hiring_Wave','Hiring wave'),('Department','Department'),('Job_Role','Job role')]:
        sel=pick(label,d[col])
        if sel!='All': d=d[d[col]==sel]
    st.caption('All channels included in workforce targets. Use Compare hiring to explore individual sources.')
    st.divider()
    st.caption('Praxis Business School · Group 10  \nGenerative AI for Managers')
a=raw[raw.Job_ID.isin(d.Job_ID)]
t=plan(a,d)
k=kpi(a)
gap=int(t.Gap.sum())
target=int(t.Required_Headcount.sum())
balance=int(t.Balance.sum())
g=t.groupby('Department',as_index=False)[['Required_Headcount','Joined','Gap','Active','Spend','Approved_Budget','On_time']].sum().sort_values('Gap',ascending=False)
st.caption(f"SYNTHETIC DATA   /   {d.Reporting_Date.max():%d %b %Y}   /   {len(d)} requisitions   /   {len(a):,} applications")
st.title(page)
if page=='Overview':
    cards([('Applications',f'{len(a):,}'),('Joined',k['Joined']),('Hiring conversion',fmt(k['Hire rate'],'%')),('Open positions',gap)])
    cards([('Cost per hire',money(k['Cost per hire'])),('Mean days to hire',fmt(k['Days to hire'])),('Offer acceptance',fmt(k[rates[3]],'%')),('Demand filled',fmt(ratio(k['Joined'],target),'%'))])
    left,right=st.columns(2)
    with left:
        st.subheader('Where applications progress')
        chart(go.Figure(go.Funnel(y=labels,x=[k[l] for l in labels],textinfo='value+percent initial',marker_color=[navy,'#315c7b','#447b95','#248b94',teal,'#006253'])))
    with right:
        st.subheader('Hiring against demand')
        chart(px.bar(g,y='Department',x=['Joined','Gap'],orientation='h',color_discrete_sequence=[teal,'#D7E3EC'],text_auto=True,labels={'value':'Positions','variable':''}).update_yaxes(autorange='reversed',title=''),axis='Positions')
    st.subheader('Management priorities')
    best=compare(a,'Source').dropna(subset=['Cost per hire']).sort_values('Cost per hire')
    if len(best):
        b=best.iloc[0]
        st.write(f"**Sourcing** · {b.Source} had the lowest observed cost per hire at {money(b['Cost per hire'])} across {b.Joined} joins. Compare similar roles before shifting spend.")
    st.write(f"**Capacity** · {g.iloc[0].Department} has {g.iloc[0].Gap} unfilled positions. Review overdue requisitions with hiring managers before extending targets.")
    st.write(f"**Retention through joining** · {k['Accepted']-k['Joined']} accepted offers have yet to produce a join. Check pending starts separately from withdrawals.")
    st.subheader('Monthly activity')
    z=pd.concat([a[e].dt.to_period('M').value_counts().rename(l) for e,l in zip(['Application_Date','Offer_Date','Joining_Date'],['Applied','Offered','Joined'])],axis=1).fillna(0).sort_index()
    z.index=z.index.astype(str)
    chart(px.line(z,markers=True,color_discrete_sequence=[navy,gold,teal],labels={'index':'Event month','value':'Events','variable':''}),360,monthly=True)
    st.caption('Each event is counted in its own month. Applications and joins in a month may involve different people.')
    table(pd.DataFrame([k]),'KPI summary')
elif page=='Funnel & delays':
    st.subheader('Stage conversion')
    f=pd.DataFrame([{'Transition':r,'Base':k[x],'Reached':k[y],'Did not reach':k[x]-k[y],'Conversion %':k[r]} for r,x,y in zip(rates,labels,labels[1:])])
    table(f,'Conversions')
    st.write(f"Screened means a completed review. {k['Passed']} passed screening. Including {k['Pending offers']} pending offers gives {fmt(k[rates[3]],'%')} acceptance. Among decided offers it is {fmt(k['Decided acceptance'],'%')}.")
    st.caption('Stage differences include pending cases, employer decisions and withdrawals. Only explicit withdrawals count as candidate exits.')
    days=timing(a)
    w=a[a.Application_Status=='Withdrawn'].groupby(['Outcome_Stage','Outcome_Reason']).size().reset_index(name='Withdrawals').sort_values('Withdrawals',ascending=False)
    l,r=st.columns(2)
    with l:
        st.subheader('Average waiting time')
        chart(px.bar(days,x='Mean',y='Stage',orientation='h',text_auto='.1f',color_discrete_sequence=[navy],labels={'Mean':'Calendar days','Stage':''}).update_yaxes(autorange='reversed'),350,axis='Mean wait (days)')
        st.caption('Each interval includes only those reaching its end. P90 is the 90th percentile. Stage means do not add to time to hire.')
        table(days,'Waiting times')
    with r:
        st.subheader('Candidate withdrawals')
        if len(w):
            chart(px.bar(w.groupby('Outcome_Stage',as_index=False).Withdrawals.sum(),x='Outcome_Stage',y='Withdrawals',color='Outcome_Stage',text_auto=True,color_discrete_sequence=[gold,navy,teal],labels={'Outcome_Stage':'Stage'}).update_layout(showlegend=False),290)
            top=w.iloc[0]
            st.write(f"Most frequent recorded reason at a single stage — {top.Outcome_Reason} ({top.Withdrawals} at {top.Outcome_Stage}).")
        table(w,'Withdrawal reasons')
    st.subheader('All application outcomes')
    table(a.Application_Status.value_counts().rename_axis('Status').reset_index(name='Applications'),'Outcomes')
elif page=='Compare hiring':
    by=st.radio('Group by',['Source','Department','Job_Role'],horizontal=True)
    src=pick('Limit to one channel',a.Source) if by!='Source' else 'All'
    v=compare(a if src=='All' else a[a.Source==src],by)
    m=st.selectbox('Compare metric',['Hire rate','Cost per hire','Days to hire','Joined','Applied','Spend']+rates)
    v=v.sort_values(m,ascending=m in ['Cost per hire','Days to hire','Spend'],na_position='last')
    st.caption('Rates are percentages. Spend and cost per hire are in INR. Blank means no eligible denominator. Small samples can make rankings unstable.')
    unit='%' if m in rates+['Hire rate'] else 'INR' if m in ['Spend','Cost per hire'] else ''
    axis=m+(' ('+unit+')' if unit else '')
    chart(px.bar(v,y=by,x=m,orientation='h',text_auto=',d' if m in ['Applied','Joined'] else ',.2f',hover_data=['Applied','Joined'],color_discrete_sequence=[teal]).update_yaxes(autorange='reversed',title=''),max(350,42*len(v)),axis=axis,unit=unit)
    table(v,'Performance by '+by)
elif page=='Workforce planner':
    cards([('Approved positions',target),('Joined by target',int(t.On_time.sum())),('Overdue vacancies',int(t.Overdue.sum())),('Remaining budget',money(balance))])
    st.caption(f"{int(t.Late_apps.sum())} applications arrived after their requisition target date. Confirm revised deadlines. All joins count towards fill.")
    table(g,'Department demand')
    st.subheader('What will it take to close the gap?')
    cap=int(t[['Gap','Active']].min(axis=1).sum())
    l,r,s=st.columns(3)
    with l: existing=st.number_input('Expected joins from active cases',0,cap,0,key='pipeline'+str(cap)) if cap else 0
    with r: rate=st.number_input('Future hire rate (%)',0.01,100.,max(.01,k['Hire rate']),format='%.4f',step=.5,key='rate'+str(len(a))+str(k['Joined']))
    with s: cost=st.number_input('Future cost per hire (₹)',0.,value=k['Cost per hire'] or 0.,step=500.,key='cost'+str(k['Spend']))
    rows=[]
    for label,n,p,c in [('Historical pace',0,k['Hire rate'],k['Cost per hire']),('Your plan',existing,rate,cost),('Lower conversion',existing,rate*.8,cost*1.1),('Higher conversion',existing,min(100,rate*1.2),cost*.9)]:
        if c is not None: rows.append({'Scenario':label,**scenario(gap,n,p,c,balance)})
    st.write('Each scenario assumes no incremental cost for existing cases. New applications round up. Sensitivity cases change your rate by ±20% and cost in the opposite direction by 10%. These are planning assumptions.')
    scenarios=pd.DataFrame(rows)
    if (scenarios['Budget left']<0).any(): st.warning('At least one scenario exceeds the remaining budget. Review negative balances.')
    table(scenarios,'Hiring scenarios')
    st.caption('Calculations use full precision. This pooled estimate assumes a consistent role mix. Filter by role to assess feasibility for a specific vacancy.')
    st.subheader('Requisition tracker')
    table(t.sort_values('Gap',ascending=False),'Requisitions')
elif page=='Skills gaps':
    sk=skills(a)
    st.write(f"{a.Skills_Available.isna().sum()} records with unknown skills excluded. A gap indicates a required skill missing from a profile. Verify proficiency before changing requirements.")
    st.caption('Use the department or role filter to narrow the comparison. A single application can contribute multiple skills.')
    chart(px.bar(sk.head(12),y='Skill',x='Unlisted',text_auto=True,orientation='h',hover_data=['Required','Gap %'],color_discrete_sequence=[navy]).update_yaxes(autorange='reversed'),420,axis='Applications missing the skill')
    table(sk,'Skill coverage')
else:
    st.write('Generate a management brief from the current reporting scope. Review the evidence before sending.')
    topics=['All five areas','Recruitment channels','Job descriptions','Candidate communication','Interview process','Recruitment timelines']
    topic=st.selectbox('Consultation',topics)
    q=st.text_area('Optional management question',placeholder='How could we reduce interview withdrawals over the next 30 days?',max_chars=800)
    evidence={'snapshot':str(d.Reporting_Date.max().date()),'wave':d.Hiring_Wave.unique().tolist(),
        'metrics':k,'percent_fields':rates+['Hire rate','Decided acceptance'],'currency':'INR',
        'sources':compare(a,'Source'),'department_demand':g,'role_metrics':compare(a,'Job_Role'),
        'job_requirements':a[['Job_Role','Required_Skills']].drop_duplicates(),
        'stage_days':timing(a),'skill_gaps':skills(a),
        'withdrawals':a[a.Application_Status=='Withdrawn'].groupby(['Outcome_Stage','Outcome_Reason']).size().reset_index(name='Count')}
    evidence=json.loads(pd.Series({key:json.loads(val.to_json(orient='records',double_precision=2)) if isinstance(val,pd.DataFrame) else val for key,val in evidence.items()}).to_json())
    model=st.selectbox('Free model',FREE)
    st.caption('If a route is unavailable or returns empty text, TalentIQ may try the other free route once. This can use one more free request.')
    channels=compare(a,'Source').sort_values('Hire rate',ascending=False)
    with st.expander('Review channel performance',expanded=topic=='Recruitment channels'):
        st.dataframe(channels[['Source','Applied','Joined','Hire rate','Cost per hire','Accepted / offers','Days to hire']].round(2),
                     hide_index=True,width='stretch')
        st.caption('Hire rate and offer acceptance are percentages. Costs are in INR.')
    with st.expander('Preview aggregate evidence sent to OpenRouter'):
        st.json(evidence,expanded=False)
    st.caption('OpenRouter · Free models only · Availability and model selection can vary. Generate sends your question, topic and aggregate evidence to OpenRouter and a model provider. Use synthetic data only.')
    key=st.text_input('OpenRouter API key',type='password',help='Use only your own trusted deployment. Clear this field after use.').strip()
    import re
    def report_failure(response,stage):
        status=response.status_code
        try:
            error=response.json().get('error',{})
            reason=error.get('message','').strip().lower().rstrip('.')
        except (ValueError,AttributeError,TypeError):
            reason=''
        # Only show known categories. Never echo provider payloads, headers or keys.
        auth={
            'api key expired':'Key expired. Create a new standard API key.',
            'invalid api key':'Invalid key. Check whether it was disabled or deleted. Copy the full original secret or create a new standard key.',
            'user not found':'Key or user not recognised. Check for a disabled key or a management key. Use a standard API key for inference.',
            'malformed authentication credential':'Malformed credential. Paste the original key without formatting.',
            'no api key in the authorization header':'Empty authentication header. Check the deployment and local environment.',
            'missing authentication header':'Missing or malformed authentication header. Compare the same app on your laptop.',
            'no cookie auth credentials found':'No credential reached OpenRouter. Compare the same app on your laptop. Do not paste cookies.'}
        hints={400:'Request rejected. Check model and input.',
               401:auth.get(reason,'Authentication rejected. Verify an active standard key. If the key check passes, check inference permissions.'),
               402:'Credit or spending limit. Check your account and key limits. No paid fallback was attempted.',
               403:'Access denied. Check key permissions, budgets and provider restrictions.',
               404:'No matching endpoint. Check model availability and privacy settings.',
               429:'Rate or quota limit. Check the reset time in OpenRouter.',
               503:'No available provider. Try again later.'}
        st.error(f'{stage} · HTTP {status} · '+hints.get(status,'OpenRouter request failed. Try again later.'))
    if not key:
        st.info('Paste your standard OpenRouter key. The local summary works without one.')
    elif not re.fullmatch(r'sk-or-v1-[0-9a-f]{64}',key):
        st.warning('Key format mismatch. Paste the original 73-character key beginning sk-or-v1- without quotes, spaces or Bearer. A masked preview cannot be used.')
        key=''
    st.caption('Test key checks authentication with OpenRouter only. It sends no HR data and makes no model call.')
    if st.button('Test key',disabled=not key):
        st.session_state.pop('memo',None)
        try:
            r=send(key,'key')
            if r.status_code!=200:
                report_failure(r,'Key check')
            else:
                meta=r.json()['data']
                if not isinstance(meta,dict) or not meta:
                    raise ValueError()
                st.success('Key accepted by OpenRouter. Click Generate advice to test free-model access.')
                if meta.get('limit')==0:
                    st.caption('The spending cap is $0. Leave it in place for this free-model test.')
                quota=meta.get('free_model_daily_requests') or {}
                if isinstance(quota,dict) and isinstance(quota.get('remaining'),int):
                    st.caption(f"Free requests remaining today as reported by OpenRouter — {quota['remaining']}")
        except requests.RequestException:
            st.error('OpenRouter key check could not connect. Retry once the network is available.')
        except (KeyError,ValueError,AttributeError,TypeError):
            st.error('Unexpected response to key check. No model request was sent.')
    sig=json.dumps([evidence,topic,q,model],sort_keys=True)
    if st.button('Generate advice',type='primary',disabled=not key):
        st.session_state.pop('memo',None)
        try:
            with st.spinner('Generating recommendations with OpenRouter…'):
                answer,served,finish,retried=consult(key,model,topics[1:] if topic==topics[0] else topic,q,evidence)
            st.session_state.memo=(sig,answer,served,finish,retried)
        except NoAnswer as ex:
            st.warning(str(ex))
        except requests.HTTPError as ex:
            report_failure(ex.response,'Advice request')
        except requests.RequestException:
            st.error('Connection to OpenRouter failed or timed out. Try again later.')
        except (ValueError,KeyError,TypeError,AttributeError,IndexError):
            st.error('No complete OpenRouter answer received. Try a shorter, process-focused question.')
    if st.session_state.get('memo',(None,))[0]==sig:
        st.subheader('OpenRouter draft for HR review')
        st.caption('Verify figures and proposed actions. Do not use this draft to evaluate individuals.')
        answer,served,finish,retried=st.session_state.memo[1:]
        if retried: st.caption('The second free route supplied this response.')
        if finish=='length':
            st.warning('Partial draft. The model reached its output limit. Request a shorter answer or choose the other model.')
            answer='[INCOMPLETE DRAFT] '+answer
        st.caption('Model reported by OpenRouter')
        st.text(served)
        st.text(answer)
        st.download_button('Download memo',f'# TalentIQ | {topic}\n\nOpenRouter draft · {served} · {len(a)} applications\n\n'+answer,'HR_memo.md')
    st.subheader('Local summary · rule-based')
    st.caption('Calculated from the current filters. This section is independent of OpenRouter and does not answer free-text questions.')
    summary=[f"{len(a):,} applications produced {k['Joined']} joins ({fmt(k['Hire rate'],'%')}). The remaining gap is {gap} positions.",
        f"Average hiring time was {fmt(k['Days to hire'])} days with {money(k['Cost per hire'])} spent per join."]
    eligible=channels.dropna(subset=['Cost per hire'])
    if len(eligible):
        b=eligible.sort_values('Cost per hire').iloc[0]
        summary.append(f"{b.Source} had the lowest observed cost per hire at {money(b['Cost per hire'])} across {b.Joined} joins. Compare similar roles before reallocating funds.")
    if evidence['withdrawals']:
        w=max(evidence['withdrawals'],key=lambda x:x['Count'])
        summary.append(f"Most frequent withdrawal reason within a stage — {w['Outcome_Reason']} ({w['Count']} at {w['Outcome_Stage']}).")
    for item in summary: st.write(item)
    st.download_button('Download local summary','TalentIQ | Rule-based summary (no AI)\n\n'+'\n\n'.join(summary),'Local_summary.txt')
with st.expander('How to read these metrics'):
    st.write('Counts use application records. Screening, interview, offer, acceptance and joining require dated events. Each stage rate uses the preceding stage. Offer acceptance includes pending offers in the denominator.')
    st.write('Hiring conversion divides joins by applications. Cost per hire divides all application spend by joins. Time to hire averages calendar days from application to joining for joiners only. Open applications may still convert.')
    st.write('Workforce demand sums approved headcount once per Job_ID. Each gap excludes overfills in other jobs. On-time joins include the target date. Comparisons describe synthetic cohorts and cannot establish causes or demographic fairness.')
