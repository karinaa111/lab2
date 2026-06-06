from django.shortcuts import render
from .forms import ReportForm


def is_safe(levels):
    diffs = [levels[i+1] - levels[i] for i in range(len(levels) - 1)]
    all_inc = all(1 <= d <= 3 for d in diffs)
    all_dec = all(-3 <= d <= -1 for d in diffs)
    return all_inc or all_dec


def is_safe_with_dampener(levels):
    if is_safe(levels):
        return True
    for i in range(len(levels)):
        modified = levels[:i] + levels[i+1:]
        if is_safe(modified):
            return True
    return False


def analyze_text(text):
    reports = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            levels = list(map(int, line.split()))
            if levels:
                reports.append(levels)
        except ValueError:
            continue
    return reports


def index(request):
    form = ReportForm()
    context = {'form': form}

    if request.method == 'POST':
        form = ReportForm(request.POST, request.FILES)
        if form.is_valid():
            # Get text from file or textarea
            if request.FILES.get('data_file'):
                raw = request.FILES['data_file'].read().decode('utf-8', errors='ignore')
            else:
                raw = form.cleaned_data['data_text']

            reports = analyze_text(raw)

            results = []
            safe1_count = 0
            safe2_count = 0

            for levels in reports:
                s1 = is_safe(levels)
                s2 = is_safe_with_dampener(levels)
                if s1:
                    safe1_count += 1
                if s2:
                    safe2_count += 1

                if s1:
                    status = 'safe'
                    label = '✔ Безпечний'
                elif s2:
                    status = 'dampener'
                    label = '⬡ Демпфер'
                else:
                    status = 'unsafe'
                    label = '✘ Небезпечний'

                results.append({
                    'levels': ' '.join(map(str, levels)),
                    'status': status,
                    'label': label,
                })

            context = {
                'form': form,
                'results': results,
                'safe1': safe1_count,
                'safe2': safe2_count,
                'total': len(reports),
                'unsafe_count': len(reports) - safe2_count,
                'dampener_count': safe2_count - safe1_count,
                'analyzed': True,
            }

    return render(request, 'analyzer/index.html', context)
