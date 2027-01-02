Run started:2027-01-02 10:03:44.014782+00:00

TLDR: 
## Bandit B608 — Potential SQL Injection

Severity: Medium
Confidence: Low

The reported SQL expressions were manually reviewed.

Existing mitigations:

- Database identifiers are validated using a regular expression.
- Table names are restricted through an explicit allowlist.
- User-provided values are passed through ClickHouse Connect
  parameter binding.
- Insertions use the driver's dedicated insert method.
- Database accounts follow the principle of least privilege.

Assessment: No direct interpolation of HTTP request values
was identified in the reviewed queries.

The findings are retained for transparency and future review.


FULL FINDINGS: 

Test results:
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:75:19
74	    def check_users(self):
75	        return f"""
76	            SELECT user_id
77	            FROM {self.db_name}.users
78	            LIMIT 1
79	        """
80	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:82:19
81	    def check_events(self):
82	        return f"""
83	            SELECT event_id
84	            FROM {self.db_name}.events
85	            LIMIT 1
86	        """
87	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:89:19
88	    def check_statistics(self):
89	        return f"""
90	            SELECT day
91	            FROM {self.db_name}.daily_statistics
92	            LIMIT 1
93	        """
94	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:96:19
95	    def get_users(self):
96	        return f"""
97	            SELECT
98	                user_id,
99	                username,
100	                credit,
101	                last_activity
102	            FROM {self.db_name}.users
103	        """
104	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:106:19
105	    def user_exists(self):
106	        return f"""
107	            SELECT 1
108	            FROM {self.db_name}.users
109	            WHERE user_id = %(user_id)s
110	            LIMIT 1
111	        """
112	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:114:19
113	    def existing_users(self):
114	        return f"""
115	            SELECT DISTINCT user_id
116	            FROM {self.db_name}.users
117	            WHERE user_id IN %(ids)s
118	        """
119	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:128:19
127	    def get_events(self):
128	        return f"""
129	            SELECT
130	                event_id,
131	                timestamp,
132	                winner_id,
133	                type
134	            FROM {self.db_name}.events
135	            WHERE
136	                (%(winner)s = '' OR winner_id = %(winner)s)
137	                AND
138	                (%(event_type)s = '' OR type = %(event_type)s)
139	            ORDER BY timestamp DESC, event_id DESC
140	            LIMIT %(limit)s
141	        """
142	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:151:19
150	    def get_daily(self):
151	        return f"""
152	            SELECT
153	                toDate(timestamp, 'UTC') AS day,
154	                count() AS events,
155	                uniqExact(winner_id) AS unique_winners
156	
157	            FROM {self.db_name}.events
158	
159	            WHERE toDate(timestamp, 'UTC') >=
160	                  toDate(now('UTC')) - (%(days)s - 1)
161	
162	              AND timestamp <= now('UTC')
163	
164	            GROUP BY day
165	            ORDER BY day DESC
166	        """
167	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:169:19
168	    def get_lead(self):
169	        return f"""
170	            SELECT
171	                u.user_id,
172	                u.username,
173	                ifNull(e.total, 0) AS wins
174	
175	            FROM {self.db_name}.users AS u
176	
177	            LEFT JOIN
178	            (
179	                SELECT
180	                    winner_id,
181	                    count() AS total
182	
183	                FROM {self.db_name}.events
184	
185	                GROUP BY winner_id
186	            ) AS e
187	
188	            ON u.user_id = e.winner_id
189	
190	            ORDER BY wins DESC, u.user_id ASC
191	
192	            LIMIT %(count)s
193	        """
194	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:196:19
195	    def stats(self):
196	        return f"""
197	            SELECT
198	                (
199	                    SELECT uniqExact(user_id)
200	                    FROM {self.db_name}.users
201	                ) AS total_users,
202	
203	                count() AS total_events,
204	
205	                uniqExact(winner_id) AS unique_winners,
206	
207	                uniqExact(type) AS event_types
208	
209	            FROM {self.db_name}.events
210	        """
211	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:213:19
212	    def aggregate(self):
213	        return f"""
214	            INSERT INTO {self.db_name}.daily_statistics
215	            (
216	                day,
217	                total_events,
218	                unique_winners,
219	                updated_at
220	            )
221	
222	            SELECT
223	                toDate(timestamp, 'UTC') AS day,
224	                count(),
225	                uniqExact(winner_id),
226	                now64(3, 'UTC')
227	
228	            FROM {self.db_name}.events
229	
230	            WHERE timestamp <= now('UTC')
231	
232	            GROUP BY day
233	        """
234	

--------------------------------------------------
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   CWE: CWE-89 (https://cwe.mitre.org/data/definitions/89.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b608_hardcoded_sql_expressions.html
   Location: src/database/queries.py:236:19
235	    def statistics(self):
236	        return f"""
237	            SELECT
238	                day,
239	                total_events,
240	                unique_winners
241	
242	            FROM {self.db_name}.daily_statistics FINAL
243	
244	            WHERE day >= toDate(now('UTC')) - (%(days)s - 1)
245	
246	            ORDER BY day DESC
247	        """

--------------------------------------------------

Code scanned:
	Total lines of code: 528
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 12
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 12
		Medium: 0
		High: 0
Files skipped (0):
