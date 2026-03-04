import { provideHttpClient, withFetch } from '@angular/common/http';

providers: [
  provideHttpClient(withFetch()),
]
