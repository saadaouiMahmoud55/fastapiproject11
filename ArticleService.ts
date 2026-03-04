import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from

export interface Article {
  id: number;
  nom: string;
  prix: number;
  description: string;
}

@Injectable({
  providedIn: 'root'
})
export class ArticleService {

  // ... existing code ...
  private apiUrl = 'http://localhost:8000/articles';
  // ... existing code ...

  constructor(private http: HttpClient) {}

  getArticles(): Observable<Article[]> {
    return this.http.get<Article[]>(this.apiUrl);
  }

  addArticle(article: Article): Observable<any> {
    return this.http.post(this.apiUrl, article);
  }

  deleteArticle(id: number): Observable<any> {
    return this.http.delete(`${this.apiUrl}/${id}`);
  }

}
