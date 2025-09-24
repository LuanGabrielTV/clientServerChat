package com.example.demo.controller;

import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import com.example.demo.dtos.GrupoDTO;
import com.example.demo.dtos.MensagemDTO;
import com.example.demo.model.Grupo;
import com.example.demo.model.Mensagem;
import com.example.demo.services.GrupoService;
import lombok.RequiredArgsConstructor;

@RestController
@RequestMapping("/grupos")
@RequiredArgsConstructor
public class GrupoController {
    
    private final GrupoService grupoService;

    @PostMapping("/")
    public ResponseEntity<Grupo> criarGrupo(@RequestBody GrupoDTO grupoDTO) {
        Grupo grupo = grupoService.criarGrupo(grupoDTO);
        return ResponseEntity.status(HttpStatus.CREATED).body(grupo);
    }

    @GetMapping("/")
    public ResponseEntity<List<Grupo>> listarGrupos(){
        List<Grupo> grupos = grupoService.listarGrupos();
        return ResponseEntity.ok().body(grupos);
    }

    @GetMapping("/{id}/mensagens/{cursor}/{limite}")
    public ResponseEntity<List<Mensagem>> listarMensagensPorGrupo(@PathVariable(value = "id") String id, @PathVariable(value = "cursor") String cursor, @PathVariable(value = "limite") int limite){
        List<Mensagem> mensagens = grupoService.listarMensagensPorGrupo(id, cursor, limite) ;
        return ResponseEntity.ok().body(mensagens);
    }

}
