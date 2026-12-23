{{ define "pluswatch.name" }}
pluswatch
{{ end }}

{{ define "pluswatch.fullname" }}
{{ .Release.Name }}
{{ end }}

{{ define "pluswatch.labels" }}
app.kubernetes.io/name: {{ include "pluswatch.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version | replace "+" "_" }}
{{ end }}

{{ define "pluswatch.selectorLabels" }}
app.kubernetes.io/name: {{ include "pluswatch.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{ end }}