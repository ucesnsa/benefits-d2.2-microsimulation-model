"""Make the LITE view of the all-country provider tool from the plain-language provider tool of
September 2026 (`plain_language_source.html`, a provider-only page for Spain, Italy, Greece and the
United Kingdom), read-only.

Three sentences name the model and the survey. For a country whose income effect is derived
rather than modelled (D.derived) they say so instead; for the modelled countries every sentence
renders exactly as before. Each patch is asserted to match once.

Run: py make_lite_template.py  ->  lite_template.html (placeholders @@DATA@@ etc. kept)
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paths import LITE_SOURCE as SRC  # noqa: E402
OUT = os.path.join(HERE, "lite_template.html")
t = io.open(SRC, encoding="utf-8").read()


def sub(old, new):
    global t
    n = t.count(old)
    assert n == 1, "patch anchor found %d times: %r" % (n, old[:90])
    t = t.replace(old, new)


# Home: how extra income is worked out.
sub('It is worked out with <span data-f="engine"></span>, a model of the tax and benefit system run on <span data-f="survey"></span>.',
    '<span data-f="incomehow"></span>')
# Price-base line.
sub('extra income is at <span data-f="incomeyear"></span> prices, the year of the model’s income data, exactly as in the full tool.',
    'extra income is at <span data-f="incomeyear"></span> prices<span data-f="incomeyearwhy"></span>')
# The field values, and the footnote.
sub('    footnote:"Built on the BENEFITS D2.2 Microsimulation Valuation Tool: "+D.engine+", run on "+D.survey+". Costs and outcome values at 2024 prices; extra income at "+D.incomeYear+" prices. Figures only, no personal data.",incomeyear:D.incomeYear};',
    '    footnote:(D.derived'
    '?"Built on the BENEFITS D2.2 Microsimulation Valuation Tool. There is no microsimulation for "+D.countryName+": extra income is estimated from national minimum-income data. Costs and outcome values at 2024 prices; extra income at "+D.incomeYear+" prices. Figures only, no personal data."'
    ':"Built on the BENEFITS D2.2 Microsimulation Valuation Tool: "+D.engine+", run on "+D.survey+". Costs and outcome values at 2024 prices; extra income at "+D.incomeYear+" prices. Figures only, no personal data."),'
    'incomeyear:D.incomeYear,\n'
    '    incomehow:(D.derived'
    '?"For "+D.countryName+" there is no model run, so it is estimated from national data on the minimum-income scheme: what the scheme pays and how many people it reaches. Treat it as an estimate."'
    ':"It is worked out with "+D.engine+", a model of the tax and benefit system run on "+D.survey+"."),\n'
    '    incomeyearwhy:(D.derived?", the year of the national data it is estimated from.":(D.code==="GB"'
    '?", the model’s 2023-24 income data brought to 2024-25 prices on the GDP deflator, exactly as in the full tool."'
    ':", the model’s 2023 income data brought to 2024 prices on the GDP deflator, exactly as in the full tool."))};')
# Currency label in brackets: the bare code (identical for the euro and the pound).
sub('Yearly running cost (<span data-f="cur"></span>)', 'Yearly running cost (<span data-f="curlabel"></span>)')
sub('F={country:D.countryName,cur:CUR,', 'F={country:D.countryName,cur:CUR,curlabel:CUR.trim(),')

# The running cost follows the service until the user types one (the fix made in the full
# tool, 2026-09-30): filled as people x the cost per person in force.
sub('function render(){', 'var COST_TOUCHED=false;\nfunction render(){\n  (function(){if(COST_TOUCHED)return;var s=svcByName($("f-svc").value);if(!s)return;'
    'var uc=(UC[s.name]!=null&&isFinite(UC[s.name]))?UC[s.name]:s.unitCost;'
    '$("f-cost").value=String(Math.round((+$("f-people").value||0)*uc));})();')
sub('<div><b>Yearly running cost</b>Everything the service costs in a year: staff, rent, materials.</div>',
    '<div><b>Yearly running cost</b>Everything the service costs in a year: staff, rent, materials. Until you type your own, '
    'the tool fills it in as the people you help times our cost per person for the service.</div>')
# The worked example matches the new defaults: 12 staff, not 10, so a new user does not start at 100% full.
sub('For example, 10 staff taking 50 clients each can help 500 people a year.',
    'For example, 12 staff helping 50 people each can help 600 people a year.')
sub('  ["f-people","f-cost","f-prof","f-eps","f-ref","f-staff","f-casesper","f-shock"].forEach(function(id){',
    '  $("f-cost").addEventListener("input",function(){COST_TOUCHED=true;});\n'
    '  ["f-people","f-cost","f-prof","f-eps","f-ref","f-staff","f-casesper","f-shock"].forEach(function(id){')
# The cash floor at the panel's price base, as in the full tool.
sub('const pbW=bandWt*10/(k*UNITS_M*HH_SIZE),pbU=bandUnwt*10/(k*UNITS_M*HH_SIZE),',
    'const UP=(D.uprate||1),pbW=bandWt*10/(k*UNITS_M*HH_SIZE)*UP,pbU=bandUnwt*10/(k*UNITS_M*HH_SIZE)*UP,')

# Wording asked for by providers who tested the tool. Social services speak of the people they
# help, not of clients; the lowest-income group is named by its incomes; and a provider that
# counts households is told how to convert, for the caseload as well as the count.
sub('<b>People you help each year</b>Count individual people, not households or visits.</div>',
    '<b>People you help each year</b>Count individual people, not households or visits. If you count '
    'households, multiply them by the average size of the households you serve.</div>')
sub('<b>Staff who work with clients</b>People who work directly with the people you help.</div>',
    '<b>Front-line staff</b>Staff who work directly with the people you help.</div>')
sub('<b>Clients each takes a year</b>How many people one staff member can help in a year.</div>',
    '<b>People each helps a year</b>How many people one staff member can help in a year. '
    'If you count cases in households, multiply by the same average household size.</div>')
sub('Your team’s capacity is your staff multiplied by the clients each can take a year.',
    'Your team’s capacity is your staff multiplied by the people each can help a year.')
sub('<label for="f-staff">Staff who work with clients</label>',
    '<label for="f-staff">Front-line staff</label>')
sub('<label for="f-casesper">Clients each takes a year</label>',
    '<label for="f-casesper">People each helps a year</label>')
sub('and how many clients one staff member takes, are assumptions',
    'and how many people one staff member helps, are assumptions')
sub('"Type in your staff and how many clients each takes a year to check whether your team has room."',
    '"Type in your staff and how many people each helps a year to check whether your team has room."')
sub('var capS="Your team can take "+cnt(r.capacity)+" clients a year (',
    'var capS="Your team has room for "+cnt(r.capacity)+" people a year (')
sub('" clients one staff member takes."', '" people one staff member helps."')
sub('" clients each."', '" people each."')
sub('"How demand responds and how many clients one staff member takes are assumptions',
    '"How demand responds and how many people one staff member helps are assumptions')
sub('The poorest 30% of people, the next 30% on low-to-middle incomes, or a mix of everyone.',
    'The 30% of people with the lowest incomes, the next 30% on low-to-middle incomes, or a mix of everyone.')
sub('"Lowest incomes (deciles 1-3)":"Lowest incomes (poorest 30%)"',
    '"Lowest incomes (deciles 1-3)":"The 30% with the lowest incomes"')
sub('divide your household cost by your average household size first.',
    'divide your household cost by the average size of the households you serve first.')
sub('<p>Five things you already know. Everything else', '<p>Have these ready before you start. Everything else')
sub('A gain to a poorer household counts for more than the same gain to a richer one', 'A gain to a low-income household counts for more than the same gain to a higher-income one')
sub('and gains to poorer people count for more.</div>', 'and gains to people on low incomes count for more.</div>')
sub('<b class="t">Extra weight for poorer households</b>', '<b class="t">Extra weight for low-income households</b>')
sub('1 gain counts when it goes to someone poorer.', '1 gain counts when it goes to someone on a low income.')
sub('the stronger settings count gains to poorer people for more.', 'the stronger settings count gains to people on low incomes for more.')
sub('<td>Extra weight for poorer households</td>', '<td>Extra weight for low-income households</td>')
sub('<label for="f-eps">Extra weight for poorer households</label>', '<label for="f-eps">Extra weight for low-income households</label>')
sub('<small>before the extra weight for poorer households</small>', '<small>before the extra weight for low-income households</small>')
# Money or vouchers handed out, exactly as the full tool counts them: on both sides. The amount
# joins the running cost under the ratio, and it takes the place of the borrowed income pattern
# in the extra income, at face value times the same weight for who gets it. The extra people a
# rise in unemployment brings are priced with it too. Blank means none, and nothing changes.
sub('the tool fills it in as the people you help times our cost per person for the service.</div>',
    'the tool fills it in as the people you help times our cost per person for the service. Leave out '
    'money you hand out: it has its own box.</div>\n'
    '      <div><b>Money you hand out</b>Cash, prepaid cards, vouchers, food, or bills you pay '
    'for the people you help, in a year, at face value. Leave it empty if you hand out nothing. The tool '
    'adds it to your costs, and counts it as income for the people you help, with extra weight because '
    'it goes to people on low incomes. It then takes the place of our estimate of the extra income your '
    'service brings.</div>')
sub('<div class="field"><label for="f-cost">Yearly running cost (<span data-f="curlabel"></span>)</label>'
    '<input id="f-cost" type="number" min="0" step="1" inputmode="numeric"></div>',
    '<div class="field"><label for="f-cost">Yearly running cost (<span data-f="curlabel"></span>)</label>'
    '<input id="f-cost" type="number" min="0" step="1" inputmode="numeric"></div>\n'
    '      <div class="field"><label for="f-paid">Money you hand out (<span data-f="curlabel"></span> a year)</label>'
    '<input id="f-paid" type="number" min="0" step="1" inputmode="numeric" placeholder="None"></div>')
sub('/* c: {sv, people, cost, prof, eps, ref, staff, casesPer, shock, uc}.',
    '/* c: {sv, people, cost, prof, eps, ref, staff, casesPer, shock, paid, uc}.')
sub('  const cashfloor=people*pbW,engineInc=people*pbU;',
    '  const paidRaw=(c.paid==null?"":String(c.paid).trim()),paidV=parseFloat(paidRaw),'
    'paid=(paidRaw!==""&&isFinite(paidV)&&paidV>0)?paidV:0,paidPer=(paid>0&&people>0)?paid/people:0;\n'
    '  const cashfloor=paid>0?paid*kappa:people*pbW,engineInc=paid>0?paid:people*pbU;')
sub('  const bcrRaw=cost===""?null:head[1]/(+cost);',
    '  const costAll=cost===""?"":(+cost)+paid;\n  const bcrRaw=costAll===""?null:head[1]/costAll;')
sub('  const bcrL=bcr==null?null:head[0]/(+cost), bcrH=bcr==null?null:head[2]/(+cost);',
    '  const bcrL=bcr==null?null:head[0]/costAll, bcrH=bcr==null?null:head[2]/costAll;')
sub('  const addBudget=unmetC*uCost;', '  const addBudget=unmetC*(uCost+paidPer);')
sub('  const budCls=demandClasses(s).concat(unitCostClasses(s,c.uc));',
    '  const budCls=demandClasses(s).concat(unitCostClasses(s,c.uc)).concat(paid>0?["user_supplied"]:[]);')
sub('  return {s,o,people,cost,prof,', '  return {s,o,people,cost,paid,paidPer,costAll,prof,')
sub('shock:$("f-shock").value,uc:UC};}', 'shock:$("f-shock").value,paid:$("f-paid").value,uc:UC};}')
sub('  var verdict="",body="",cap="",floor="";',
    '  var verdict="",body="",cap="",floor="",PLUS=r.paid>0?", plus the "+money(r.paid)+" you hand out":"";')
sub('back for every "+CUR+"1 spent, counting extra income only.";',
    'back for every "+CUR+"1 spent, counting "+(r.paid>0?"the money you hand out":"extra income")+" only.";')
sub('body="The tool can count only part of this service’s value: the extra income it brings "+cnt(r.people)'
    '+" people a year, about "+approx(hasC)+". Your running cost is "+money(+r.cost)+" a year.";',
    'body="The tool can count only part of this service’s value: "+(r.paid>0?"the "+money(r.paid)+" it hands to "'
    '+cnt(r.people)+" people a year, with extra weight because it goes to people on low incomes, about ":'
    '"the extra income it brings "+cnt(r.people)+" people a year, about ")+approx(hasC)+". Your running cost is "'
    '+money(+r.cost)+" a year"+PLUS+".";')
sub('The service costs "+money(+r.cost)+" a year to run. Even the low estimate',
    'The service costs "+money(+r.cost)+" a year to run"+PLUS+". Even the low estimate')
sub('The service costs "+money(+r.cost)+" a year to run.";',
    'The service costs "+money(+r.cost)+" a year to run"+PLUS+".";')
sub('against a running cost of "+money(+r.cost)+" a year.";',
    'against a running cost of "+money(+r.cost)+" a year"+PLUS+".";')
sub('against a running cost of "+money(+r.cost)+" a year. Even the high estimate',
    'against a running cost of "+money(+r.cost)+" a year"+PLUS+". Even the high estimate')
sub('var parts=[["Extra income for the people you help",r.cashfloor,',
    'var parts=[[r.paid>0?"Money you hand out, with extra weight for low incomes":"Extra income for the people you help",r.cashfloor,')
sub('(valued?"Based on "+GRADE_PLAIN[gv]+".":"Extra income only, worked out with "+D.engine+". The rest is not counted.")+"</dd>";',
    '(valued?"Based on "+GRADE_PLAIN[gv]+".":(r.paid>0?"The money you hand out only. The rest is not counted.":'
    '"Extra income only, worked out with "+D.engine+". The rest is not counted."))+"</dd>";\n'
    '  if(r.paid>0)sl+="<dt>Money you hand out</dt><dd>Your own figure, "+money(r.paid)+" a year. It is added to '
    'your costs and counted as income for the people you help, with extra weight because it goes to people on '
    'low incomes, in place of our estimate of the extra income your service brings.</dd>";')
sub('''var um=r.budUser?'<span class="mark" title="rests on a cost per person you entered">†</span>':"";''',
    '''var um=r.budUser?'<span class="mark" title="rests on a figure you entered">†</span>':"";\n'''
    '''  var pm=r.paid>0?'<span class="mark" title="rests on the money you hand out, which you entered">†</span>':"";''')
sub('''<tr><td>Cash-equivalent floor<small>extra income, weighted for who gets it</small></td><td class="n" data-w="cashfloor">'+money(r.cashfloor)+'</td></tr>''',
    '''<tr><td>Cash-equivalent floor<small>'+(r.paid>0?'the money you hand out, weighted for who gets it':'extra income, weighted for who gets it')+'</small></td><td class="n" data-w="cashfloor">'+money(r.cashfloor)+pm+'</td></tr>''')
sub('''<tr><td>Engine income (unweighted)<small>extra income, every '+CUR+'1 counted the same</small></td><td class="n" data-w="engine">'+money(r.engineInc)+'</td></tr>''',
    '''<tr><td>'+(r.paid>0?'Money handed out (unweighted)<small>at face value':'Engine income (unweighted)<small>extra income, every '+CUR+'1 counted the same')+'</small></td><td class="n" data-w="engine">'+money(r.engineInc)+pm+'</td></tr>''')
sub('''<td class="n" data-w="mono">'+b3(r.mono)+'</td></tr>''',
    '''<td class="n" data-w="mono">'+b3(r.mono)+pm+'</td></tr>''')
sub('''<td class="n" data-w="head"><b>'+b3(r.head)+'</b></td></tr>''',
    '''<td class="n" data-w="head"><b>'+b3(r.head)+'</b>'+pm+'</td></tr>''')
sub('''   +'<tr><td><b>Benefit-cost ratio (BCR)</b>''',
    '''   +(r.paid>0?'<tr><td>Cost the ratio divides by<small>your running cost plus the money you hand out</small></td><td class="n" data-w="costall">'+(r.costAll===""?"n/a":money(r.costAll))+pm+'</td></tr>':'')\n'''
    '''   +'<tr><td><b>Benefit-cost ratio (BCR)</b>''')
sub('''<td class="n" data-w="bcr">'+(r.bcr==null?"n/a":r.bcr.toFixed(2))+'</td></tr>''',
    '''<td class="n" data-w="bcr">'+(r.bcr==null?"n/a":r.bcr.toFixed(2))+pm+'</td></tr>''')
sub('''<small>priced at '+money(r.uCost)+' per person, '+(r.uOwn?"your figure":"our estimate")+'</small>''',
    '''<small>priced at '+money(r.uCost)+' per person, '+(r.uOwn?"your figure":"our estimate")+(r.paidPer>0?', plus '+money(r.paidPer)+' per person you hand out':'')+'</small>''')
sub('<b>†</b> means the figure uses a cost per person you entered;',
    '<b>†</b> means the figure uses a figure you entered: a cost per person, or the money you hand out;')
sub('+(r.uOwn?" (your figure)":" (our estimate)")+". ";',
    '+(r.uOwn?" (your figure)":" (our estimate)")+(r.paidPer>0?", plus "+money(r.paidPer)+" per person you hand out":"")+". ";')
sub('if(!valued) sm+="the tool can count only the extra income the service brings them: about "+approx(hasC)+" a year.',
    'if(!valued) sm+=(r.paid>0?"the tool can count only the "+money(r.paid)+" the service hands them, with extra '
    'weight because it goes to people on low incomes: about ":"the tool can count only the extra income the '
    'service brings them: about ")+approx(hasC)+" a year.')
sub('sm+=" Against a yearly running cost of "+money(+r.cost)+", that is "',
    'sm+=" Against a yearly running cost of "+money(+r.cost)+(r.paid>0?", plus the "+money(r.paid)+" handed out":"")+", that is "')
sub('["f-people","f-cost","f-prof","f-eps","f-ref","f-staff","f-casesper","f-shock"].forEach(',
    '["f-people","f-cost","f-paid","f-prof","f-eps","f-ref","f-staff","f-casesper","f-shock"].forEach(')
for word in ("client", "Client", "poorest"):
    assert word not in t, "%r survives in the lite view" % word

io.open(OUT, "w", encoding="utf-8", newline="\n").write(t)
print("lite_template.html", len(t.encode("utf-8")), "bytes")
