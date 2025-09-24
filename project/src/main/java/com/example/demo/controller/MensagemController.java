package com.example.demo.controller;

import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.messaging.handler.annotation.MessageMapping;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;
import com.example.demo.dtos.MensagemDTO;
import com.example.demo.model.Mensagem;
import com.example.demo.services.MensagemService;
import lombok.RequiredArgsConstructor;

@RestController
@RequiredArgsConstructor
public class MensagemController {


    private final MensagemService mensagemService;

    @PostMapping("/mensagem")
    public ResponseEntity<String> criarMensagem(@RequestBody MensagemDTO mensagemDTO) {
        return this.mensagemService.criarMensagem(mensagemDTO);
    }

    @GetMapping("/mensagem")
    public ResponseEntity<List<Mensagem>> listarMensagens(){
        List<Mensagem> mensagens = this.mensagemService.listarMensagens();

        return ResponseEntity.ok().body(mensagens);
    }

    @MessageMapping("/chat")
    public void connect() {
        System.out.println("CONECTADO");
    }
}