package com.example.demo.services;

import java.util.List;
import org.springframework.stereotype.Service;
import com.example.demo.dtos.GrupoDTO;
import com.example.demo.model.Grupo;
import com.example.demo.model.Mensagem;
import com.example.demo.repository.GrupoRepository;
import com.example.demo.repository.MensagemRepository;

import lombok.RequiredArgsConstructor;

@Service
@RequiredArgsConstructor
public class GrupoService {

    private final GrupoRepository grupoRepository;
    private final MensagemRepository mensagemRepository;

    public Grupo criarGrupo(GrupoDTO grupoDTO) {
        Grupo grupo = new Grupo();
        grupo.setNome(grupoDTO.getNome());
        return grupoRepository.save(grupo);
    }

    public List<Grupo> listarGrupos() {
        return grupoRepository.findAll();
    }

    public List<Mensagem> listarMensagensPorGrupo(String grupoId, String cursor, int limite) {
        return mensagemRepository.listarMensagensPorGrupo(grupoId, cursor, limite);
    }

}
